"""
handover — a TCAS-style paired manoeuvre against the V6+V4 pile-up.
(December 2026)

TCAS resolves a conflict with complementary advisories: one aircraft climbs,
the other descends, and the pair agree which. The sharding analogue tried
here is a HANDOVER: a wide node that cannot shrink (some sector in the half
it would drop has too few other copies) picks ONE small partner and asks it
to grow over the thinnest such sector. Once the partner holds it, the wide
node's ordinary V6 shrink can go through. Growing comes first, so the copy
count never drops during the swap; safety is still V6's re-check.

Rules (all on top of V6+V4, kitsune2's feat/sharding-v6 rule plus the V4
expanding-ring repair):
  WIDE      a node whose block is at least WIDE_X times the even share
            (S * R / visible nodes) in its own view.
  STUCK     its shrink condition fails (a sector of its vacate half has
            fewer than R + 1 other copies, counting announced leavers as
            gone), persistently: shrink_k * own lag, as a shrink would need.
  PARTNER   among nodes whose next grow (sibling half) contains the thinnest
            stuck sector and who would stay at least 4x smaller than the
            wide node: smallest first, then lowest id (the TCAS ordering).
            Chosen from the wide node's stale view.
  REQUEST   arrives after the requester's lag. The partner grows if it is
            alive, idle, and the request still fits its current level.
            One request at a time per wide node; next one after
            intent_delay + lag.
  HOLD      a partner that grew for a handover does not shrink for HOLD
            ticks, so it does not race the wide node out of the same sector.

Arms (N = 200, ring 512, clamp 2, 40% killed at t = 2500, run to 4000):
  V6+V4 R5 (today), V6+V4+handover R5 and R6, V7+V4 R5 and R6.
Seeds as obstacle_doors (SEED_BASE + 0..), so the V6+V4 and V7+V4 R5 rows
face the same worlds as there.

Usage: python sim/handover.py [--seeds N] [--procs P]
Output: results/handover.md, results/handover.jsonl
"""
from __future__ import annotations
import argparse, json, math, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world, sibling_half, vacate_half
from fly_vs_v7 import ALONG, V7ARM, RESULTS_DIR
from repair_v7 import top_share
from v6_study import SEED_BASE
from obstacle_doors import DoorSim, STORM_AT, TICKS

N, FLOOR = 200, 5
WIDE_X = 4          # wide = block >= 4x the even share
SMALL_GAP = 2       # partner stays >= 2 levels (4x) below the wide node
HOLD = 300          # ticks a partner may not shrink after a handover grow
# mode: None, "ho" (stuck wide node asks a partner), "real" (grow only on a
# real shortage: announced leavers no longer count as gone for growing),
# "succ" ("real" plus the leaver names one successor).
ARMS = {"V6+V4 R5": ("V6+V4", 5, None),
        "V6+V4+HO R5": ("V6+V4", 5, "ho"),
        "V6+V4 real-only R5": ("V6+V4", 5, "real"),
        "V6+V4+successor R5": ("V6+V4", 5, "succ"),
        "V7+V4 R5": ("V7+V4", 5, None),
        "V6+V4 real-only R6": ("V6+V4", 6, "real"),
        "V7+V4 R6": ("V7+V4", 6, None),
        "V6+V4 real-only R7": ("V6+V4", 7, "real"),
        "V7+V4 R7": ("V7+V4", 7, None)}


class HandoverSim(DoorSim):
    def __init__(self, *a, mode=None, **kw):
        super().__init__(*a, **kw)
        self.mode = mode
        self.handover = mode in ("ho", "succ")
        self.ho_acc = {}          # aid -> ticks wide-and-stuck persisted
        self.ho_next = {}         # aid -> earliest tick for its next request
        self.ho_hold = {}         # aid -> no shrink before this tick
        self.ho_pending = []      # (deliver_t, partner, sector, requester)
        self.ho_requests = self.ho_grows = self.ho_declined = 0
        self._held_cfg = replace(self.cfg, shrink_k=1e9)
        self._zero_icov = np.zeros(self.cfg.sectors, dtype=np.int16)

    def _view(self, a):
        """Under "real"/"succ", announced leavers are not counted as gone
        for GROWING (V6 grow, V4 repair). icov is read only by growth; the
        leaver's own re-check uses ilist, unchanged."""
        cov, lvl, icov, il = super()._view(a)
        if self.mode in ("real", "succ"):
            icov = self._zero_icov
        return cov, lvl, icov, il

    # -------------------------------------------------------------- partner
    def _decide(self, a):
        before = a.intent_at
        if self.handover and self.ho_hold.get(a.aid, -1) > self.t:
            base, self.cfg = self.cfg, self._held_cfg
            try:
                super()._decide(a)
            finally:
                self.cfg = base
        else:
            super()._decide(a)
        if self.mode == "succ" and before < 0 and a.intent_at >= 0:
            self._name_successor(a)
        if self.mode == "ho":
            self._maybe_request(a)

    # ------------------------------------------------------------ requester
    def _maybe_request(self, a):
        cfg, t = self.cfg, self.t
        if (not a.alive or a.sync_until >= 0 or a.intent_at >= 0
                or a.level <= 0):
            self.ho_acc[a.aid] = 0
            return
        cov, lvl, icov, _il = self._view(a)
        visible = int((lvl[:len(self.agents)] >= 0).sum())
        share = cfg.sectors * cfg.redundancy / max(visible, 1)
        if (1 << a.level) < WIDE_X * share:
            self.ho_acc[a.aid] = 0
            return
        vs, ve = vacate_half(a.home, a.level, cfg.log2s)
        others = (cov[vs:ve] - icov[vs:ve]).astype(np.int32)
        if int(lvl[a.aid]) >= a.level:
            others -= 1
        thin = np.nonzero(others < cfg.redundancy + 1)[0]
        if not len(thin):
            self.ho_acc[a.aid] = 0
            return
        acc = self.ho_acc.get(a.aid, 0) + cfg.eval_every
        self.ho_acc[a.aid] = acc
        if acc < math.ceil(cfg.shrink_k * a.lag) or \
                t < self.ho_next.get(a.aid, -1):
            return
        x = vs + int(thin[np.argmin(others[thin])])
        best = None
        for b in self.agents:
            lb = int(lvl[b.aid]) if b.aid < lvl.shape[0] else -1
            if b.aid == a.aid or lb < 0 or lb >= cfg.log2s:
                continue
            if lb + 1 > a.level - SMALL_GAP:
                continue
            ws, we = sibling_half(b.home, lb, cfg.log2s)
            if ws <= x < we:
                key = (lb, b.aid)
                if best is None or key < best:
                    best = key
        self.ho_next[a.aid] = t + cfg.intent_delay + a.lag
        if best is None:
            return
        self.ho_requests += 1
        self.ho_pending.append((t + a.lag, best[1], x, a.aid, SMALL_GAP))

    def _name_successor(self, a):
        """The leaver, as it announces, names ONE node to grow over the
        thinnest sector it would leave below R (counting other announced
        leavers as gone, from its own stale view). Smallest first, then
        lowest id; the successor must end no bigger than the leaver."""
        cfg = self.cfg
        cov, lvl, icov, _il = DoorSim._view(self, a)    # with announcers
        vs, ve = vacate_half(a.home, a.level, cfg.log2s)
        after = (cov[vs:ve] - icov[vs:ve]).astype(np.int32)
        if int(lvl[a.aid]) >= a.level:
            after -= 1
        thin = np.nonzero(after < cfg.redundancy)[0]
        if not len(thin):
            return
        x = vs + int(thin[np.argmin(after[thin])])
        best = None
        for b in self.agents:
            lb = int(lvl[b.aid]) if b.aid < lvl.shape[0] else -1
            if b.aid == a.aid or lb < 0 or lb >= cfg.log2s:
                continue
            if lb + 1 > a.level - 1:
                continue
            ws, we = sibling_half(b.home, lb, cfg.log2s)
            if ws <= x < we and (best is None or (lb, b.aid) < best):
                best = (lb, b.aid)
        if best is None:
            return
        self.ho_requests += 1
        self.ho_pending.append((self.t + a.lag, best[1], x, a.aid, 1))

    # ------------------------------------------------------------- delivery
    def step(self):
        if self.ho_pending:
            t, cfg = self.t, self.cfg
            due = [r for r in self.ho_pending if r[0] <= t]
            self.ho_pending = [r for r in self.ho_pending if r[0] > t]
            for _t, pid, x, rid, gap in due:
                p, r = self.agents[pid], self.agents[rid]
                ok = (p.alive and r.alive and p.sync_until < 0
                      and p.intent_at < 0 and p.level < cfg.log2s
                      and p.level + 1 <= r.level - gap)
                if ok:
                    ws, we = sibling_half(p.home, p.level, cfg.log2s)
                    ok = ws <= x < we
                if ok:
                    self._start_grow(p)
                    self.ho_hold[pid] = t + HOLD
                    self.ho_grows += 1
                else:
                    self.ho_declined += 1
        super().step()


def run(args):
    arm, seed = args
    rule, r, ho = ARMS[arm]
    cfg = replace(Config(seed=seed), n_agents=N, clamp_min_peers=2,
                  redundancy=r)
    ini, ev, jo = make_world(cfg, TICKS, storm_at=STORM_AT, storm_frac=0.40)
    sim = HandoverSim(cfg, ALONG if rule == "V6+V4" else V7ARM, ev, ini, jo,
                      mode=ho)
    below, stored, top_pre, sync_pre, grows_pre = [], None, None, 0, 0
    for t in range(TICKS):
        if t == STORM_AT - 1:
            sizes = [1 << a.level for a in sim.agents if a.alive]
            stored, top_pre = int(sum(sizes)), top_share(sizes)
            sync_pre, grows_pre = sim.sync_cost, sim.ho_grows
            ann_pre = sim.announces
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
                announces_pre=ann_pre, ho_requests=sim.ho_requests, ho_grows_pre=grows_pre,
                ho_grows=sim.ho_grows, ho_declined=sim.ho_declined)


def table(rows, seeds):
    med = lambda v: float(np.median(v)) if v else float("nan")
    L = [f"# Handover against the pile-up (N = {N}, ring 512, clamp 2; 40% "
         f"killed at t = {STORM_AT}; {seeds} seeds per arm)", "",
         "| arm | stored before kill | busiest 10% hold | copied before kill "
         "| copied after | runs losing data (at kill tick) | sector-ticks "
         "below 5 (mean) | ticks until none below 5 (median) | handover "
         "/ successor grows before kill (mean) | announces before kill "
         "(mean) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for arm in ARMS:
        c = [x for x in rows if x["arm"] == arm]
        if not c:
            continue
        b5 = [x["back_to_5"] for x in c if x["back_to_5"] is not None]
        L.append(
            f"| {arm} | {np.mean([x['stored'] for x in c]):,.0f} | "
            f"{100 * np.mean([x['top_pre'] for x in c]):.0f}% | "
            f"{np.mean([x['copied_pre'] for x in c]):,.0f} | "
            f"{np.mean([x['copied_after'] for x in c]):,.0f} | "
            f"{sum(x['loss'] for x in c)}/{len(c)} "
            f"({sum(x['loss_at_kill'] for x in c)}) | "
            f"{np.mean([x['below5_sector_ticks'] for x in c]):,.0f} | "
            f"{med(b5):.0f} | "
            f"{np.mean([x['ho_grows_pre'] for x in c]):.1f} | "
            f"{np.mean([x['announces_pre'] for x in c]):,.0f} |")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=150)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--out", default="handover")
    a = ap.parse_args()
    arms = a.arms.split(",")
    work = [(arm, SEED_BASE + i) for i in range(a.seeds) for arm in arms]
    out = os.path.join(RESULTS_DIR, a.out + ".jsonl")
    rows = []
    with Pool(a.procs) as p, open(out, "w") as fh:
        for x in p.imap_unordered(run, work):
            rows.append(x)
            fh.write(json.dumps(x) + "\n")
            fh.flush()
    L = table(rows, a.seeds)
    open(os.path.join(RESULTS_DIR, a.out + ".md"), "w",
         encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
