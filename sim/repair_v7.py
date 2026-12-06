"""
repair_v7 — does the V4 expanding-ring repair (repair_sim.py, REPORT_stage3
§4) remove the post-die-off stall seen on real kitsune2, when put on top of
the rules kitsune2 actually has (V6+alongside, V7)? (December 2026)

The stall (k2fork sharding_scale.rs, k2_scale_stuck2.log): after a 40%
die-off at N = 50, R = 5, sectors sat at 4 copies for good, because no
survivor's sibling half contained them: growth only ever looks one
doubling up, so nobody may grow there and nobody else has a reason to.
The small-network clamp (kitsune2 default 25 peers) does not fire with 30
survivors. V4 was simulated in Stage 3 on V3 only and never ported.

V4: an agent reacts to an under-covered sector in its level+g ancestor
block (g >= 2) after grow_need + (g-1) * REPAIR_STAGGER_K * lag ticks, so
ring-near agents move first. Under V7 a repair grow is announced for the
ancestor block (Agent.repair_range, read by band_sim._start_grow); with
the plain sibling half the V7 re-check would find it healthy and withdraw.

Cases: N = 50 (clamp 2, as the real test) and N = 200 (clamp 25), R = 5,
40% killed at t = 1500, run to t = 4000. Measured: sectors below R at the
end, ticks to get every sector back to R, any loss, data copied after the
storm, repair grows; before the storm (calm): stored, busiest-10% share.

Usage: python sim/repair_v7.py [--seeds N] [--procs P]
Output: results/repair_v7.md, results/repair_v7.jsonl
"""
from __future__ import annotations
import argparse, json, math, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, block, make_world
from fly_vs_v7 import V7S, ALONG, V7ARM, RESULTS_DIR
from repair_sim import REPAIR_STAGGER_K
from v6_study import SEED_BASE

STORM_AT, TICKS = 1500, 4000


class RepairMixin:
    """V4 expanding-ring repair, as repair_sim.RepairSim, on any V7S."""
    repair = True

    def _decide(self, a):
        super()._decide(a)
        if not self.repair:
            return
        cfg = self.cfg
        acc = self.repair_acc
        if a.sync_until >= 0 or a.intent_at >= 0 or a.level >= cfg.log2s:
            acc[a.aid] = 0
            return
        cov, _lvl, icov, _il = self._view(a)
        eff = (cov - icov).astype(np.int32)
        p1s, p1e = block(a.home, a.level + 1, cfg.log2s)
        for g in range(2, cfg.log2s - a.level + 1):
            ps, pe = block(a.home, a.level + g, cfg.log2s)
            seg = eff[ps:pe].copy()
            seg[p1s - ps:p1e - ps] = cfg.redundancy
            if int(seg.min()) < cfg.redundancy:
                acc[a.aid] = acc.get(a.aid, 0) + cfg.eval_every
                need = (math.ceil(cfg.grow_k * a.lag)
                        + (g - 1) * math.ceil(REPAIR_STAGGER_K * a.lag))
                if acc[a.aid] >= need:
                    a.repair_range = (ps, pe)
                    try:
                        self._start_grow(a)
                    finally:
                        a.repair_range = None
                    self.repair_grows += 1
                    acc[a.aid] = 0
                return
        acc[a.aid] = 0


class R7S(RepairMixin, V7S):
    def __init__(self, *a, repair=True, **kw):
        super().__init__(*a, **kw)
        self.repair = repair
        self.repair_acc = {}
        self.repair_grows = 0


def top_share(sizes, frac=0.1):
    s = np.sort(np.asarray(sizes))[::-1]
    k = max(1, int(np.ceil(frac * len(s))))
    return float(s[:k].sum() / max(1, s.sum()))


def run(args):
    n, clamp, rule, rep, seed = args
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=clamp)
    ini, ev, jo = make_world(cfg, TICKS, storm_at=STORM_AT, storm_frac=0.40)
    sim = R7S(cfg, ALONG if rule == "V6+alongside" else V7ARM, ev, ini, jo,
              repair=rep)
    pre_top = None
    for t in range(TICKS):
        if t == STORM_AT - 1:
            pre_top = top_share([1 << a.level for a in sim.agents if a.alive])
            sync_pre = sim.sync_cost
        sim.step()
    m = sim.m
    S = cfg.sectors
    under = np.array(m.frac_under) * S
    after = under[STORM_AT:]
    # back at R: first tick after the storm from which no sector is below R
    nz = np.nonzero(after)[0]
    back = None if len(nz) and nz[-1] == len(after) - 1 else \
        (int(nz[-1]) + 1 if len(nz) else 0)
    return dict(n=n, clamp=clamp, rule=rule, repair=rep, seed=seed,
                pre_stored=int(sim._pre["stored"]), pre_top10=pre_top,
                end_stored=int(sim._measure()["stored"]),
                below_end=int(round(after[-1])), worst_below=int(round(after.max())),
                back=back, loss=bool(np.array(m.held_zero)[STORM_AT:].sum() > 0),
                sync_after=int(sim.sync_cost - sync_pre),
                repair_grows=int(sim.repair_grows))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    work = [(n, c, r, rep, SEED_BASE + i)
            for n, c in ((50, 2), (200, 25))
            for r in ("V6+alongside", "V7") for rep in (False, True)
            for i in range(a.seeds)]
    with Pool(a.procs) as pool:
        rows = pool.map(run, work)
    with open(os.path.join(RESULTS_DIR, "repair_v7.jsonl"), "w") as fh:
        for x in rows:
            fh.write(json.dumps(x) + "\n")
    L = [f"# V4 repair on V6+alongside and V7 ({a.seeds} seeds per row; R = 5; "
         f"40% killed at t = {STORM_AT}; run to t = {TICKS})", "",
         "| N | rule | repair | stuck at end | median ticks back to R | any loss | "
         "copied after storm | repair grows | stored before | busiest 10% before |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for n in (50, 200):
        for r in ("V6+alongside", "V7"):
            for rep in (False, True):
                c = [x for x in rows if x["n"] == n and x["rule"] == r and x["repair"] == rep]
                stuck = [x for x in c if x["back"] is None]
                backs = [x["back"] for x in c if x["back"] is not None]
                L.append(
                    f"| {n} | {r} | {'V4' if rep else '-'} | {len(stuck)}/{len(c)}"
                    f" (mean {np.mean([x['below_end'] for x in stuck]) if stuck else 0:.0f} sectors) | "
                    f"{np.median(backs) if backs else float('nan'):.0f} | "
                    f"{sum(x['loss'] for x in c)} | "
                    f"{np.mean([x['sync_after'] for x in c]):,.0f} | "
                    f"{np.mean([x['repair_grows'] for x in c]):.0f} | "
                    f"{np.mean([x['pre_stored'] for x in c]):,.0f} | "
                    f"{100*np.mean([x['pre_top10'] for x in c]):.0f}% |")
    md = os.path.join(RESULTS_DIR, "repair_v7.md")
    open(md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
