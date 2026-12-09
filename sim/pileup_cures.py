"""
pileup_cures — two cures for the V6+V4 pile-up borrowed from other fields,
after handover.py found what feeds it: precautionary growth. A node counts
an announced leaver as already gone and grows; the leaver often cancels,
and the extra copy is never given back. (December 2026)

  lease     (leases, as in DNS records and distributed locks) A grow made
            only because of announced leavers (the range was not short on
            declared copies alone) is PROVISIONAL. When the lease ends
            (intent_delay + 2 * lag_max after the grow starts, by which time
            the leavers have gone or stood down), the node tries once to
            give the half back: its shrink patience counts as already
            served, so if its ordinary shrink condition holds it announces
            at once and leaves through V6's normal re-check. If the gap
            really opened, the condition fails and the copy stays. Safety
            is untouched: every give-back is an ordinary V6 shrink.
  sizetax   (wealth "yard-sale" models: random exchange concentrates
            wealth; a small steady redistribution bounds it) A node holding
            r times the even share (S * R / visible nodes, own view) needs
            r times less patience to shrink and r times more to grow
            (r capped at 8; nodes at or below the share are unchanged).
            V4 repairs and the small-network clamp are not slowed.

Both on top of V6+V4, at R = 5 and 6, same worlds and measures as
handover.py (whose V6+V4 and V7+V4 rows are the comparison).

Usage: python sim/pileup_cures.py [--seeds N] [--procs P]
Output: results/pileup_cures.md, results/pileup_cures.jsonl
"""
from __future__ import annotations
import argparse, json, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world, sibling_half
from fly_vs_v7 import ALONG, RESULTS_DIR
from repair_v7 import top_share
from v6_study import SEED_BASE
from obstacle_doors import STORM_AT, TICKS
import handover
from handover import HandoverSim

N, FLOOR = 200, 5
TAX_CAP = 8
ARMS = {"V6+V4+lease R5": ("lease", 5), "V6+V4+lease R6": ("lease", 6),
        "V6+V4+sizetax R5": ("sizetax", 5),
        "V6+V4+sizetax R6": ("sizetax", 6)}


class CureSim(HandoverSim):
    def __init__(self, *a, cure=None, **kw):
        super().__init__(*a, mode=None, **kw)
        self.cure = cure
        self.leases = {}          # aid -> (expiry tick, level after grow)
        self.lease_made = self.lease_given_back = 0
        self._tax_cfg = {}

    # ---------------------------------------------------------------- lease
    def _start_grow(self, a):
        if (self.cure == "lease" and a.level < self.cfg.log2s
                and getattr(a, "repair_range", None) is None):
            cov, _lvl, icov, _il = self._view(a)
            ws, we = sibling_half(a.home, a.level, self.cfg.log2s)
            R = self.cfg.redundancy
            if int(cov[ws:we].min()) >= R and \
                    int((cov[ws:we] - icov[ws:we]).min()) < R:
                # A newer provisional grow extends the lease; the node gives
                # back one half per lease end, through the ordinary shrink.
                prev = self.leases.get(a.aid)
                self.leases[a.aid] = (
                    self.t + self.cfg.intent_delay + 2 * self.cfg.lag_max,
                    prev[1] if prev else a.level + 1)
                self.lease_made += 1
        super()._start_grow(a)

    def step(self):
        if self.leases:
            t = self.t
            for aid, (exp, lvl) in list(self.leases.items()):
                if exp > t:
                    continue
                a = self.agents[aid]
                if not a.alive or a.level < lvl:
                    del self.leases[aid]        # dead, or already gave it back
                elif a.sync_until >= 0 or a.intent_at >= 0:
                    # busy (syncing, or already leaving): try again shortly
                    self.leases[aid] = (t + self.cfg.eval_every, lvl)
                else:
                    del self.leases[aid]
                    a.shrink_acc = 10 ** 6      # patience counts as served
                    self.lease_given_back += 1
        super().step()

    # -------------------------------------------------------------- sizetax
    def _decide(self, a):
        if self.cure != "sizetax":
            return super()._decide(a)
        cfg = self.cfg
        _cov, lvl, _icov, _il = self._view(a)
        visible = int((lvl[:len(self.agents)] >= 0).sum())
        share = cfg.sectors * cfg.redundancy / max(visible, 1)
        r = min(TAX_CAP, (1 << a.level) / share)
        k = int(round(r * 4))           # quarter steps, for the cache
        if k <= 4:
            return super()._decide(a)
        if k not in self._tax_cfg:
            f = k / 4
            self._tax_cfg[k] = replace(cfg, shrink_k=cfg.shrink_k / f,
                                       grow_k=cfg.grow_k * f)
        base, self.cfg = cfg, self._tax_cfg[k]
        try:
            super()._decide(a)
        finally:
            self.cfg = base


def run(args):
    arm, seed = args
    cure, r = ARMS[arm]
    cfg = replace(Config(seed=seed), n_agents=N, clamp_min_peers=2,
                  redundancy=r)
    ini, ev, jo = make_world(cfg, TICKS, storm_at=STORM_AT, storm_frac=0.40)
    sim = CureSim(cfg, ALONG, ev, ini, jo, cure=cure)
    below, stored, top_pre, sync_pre, ann_pre = [], None, None, 0, 0
    for t in range(TICKS):
        if t == STORM_AT - 1:
            sizes = [1 << a.level for a in sim.agents if a.alive]
            stored, top_pre = int(sum(sizes)), top_share(sizes)
            sync_pre, ann_pre = sim.sync_cost, sim.announces
            lm, lg = sim.lease_made, sim.lease_given_back
        sim.step()
        if t >= STORM_AT:
            below.append(int((sim._last_held < FLOOR).sum()))
    below = np.array(below)
    nz = np.nonzero(below)[0]
    back5 = None if len(nz) and nz[-1] == len(below) - 1 else \
        (int(nz[-1]) + 1 if len(nz) else 0)
    after = np.array(sim.m.held_zero)[STORM_AT:]
    return dict(arm=arm, seed=seed, stored=stored, top_pre=top_pre,
                copied_pre=sync_pre, copied_after=sim.sync_cost - sync_pre,
                loss=bool(after.max() > 0), loss_at_kill=bool(after[0] > 0),
                below5_sector_ticks=int(below.sum()), back_to_5=back5,
                announces_pre=ann_pre, ho_grows_pre=0,
                leases_pre=lm, lease_givebacks_pre=lg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=150)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--out", default="pileup_cures")
    a = ap.parse_args()
    work = [(arm, SEED_BASE + i) for i in range(a.seeds)
            for arm in a.arms.split(",")]
    out = os.path.join(RESULTS_DIR, a.out + ".jsonl")
    rows = []
    with Pool(a.procs) as p, open(out, "w") as fh:
        for x in p.imap_unordered(run, work):
            rows.append(x)
            fh.write(json.dumps(x) + "\n")
            fh.flush()
    handover.ARMS = ARMS
    L = handover.table(rows, a.seeds)
    L[0] = L[0].replace("Handover against the pile-up",
                        "Pile-up cures: lease and size tax")
    L += ["", "Leases made / give-back tries before the kill (mean): " + ", ".join(
        f"{arm}: {np.mean([x['leases_pre'] for x in rows if x['arm'] == arm]):.0f}"
        f" / {np.mean([x['lease_givebacks_pre'] for x in rows if x['arm'] == arm]):.0f}"
        for arm in ARMS if "lease" in arm)]
    open(os.path.join(RESULTS_DIR, a.out + ".md"), "w",
         encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
