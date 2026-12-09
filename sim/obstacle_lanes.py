"""
obstacle_lanes — does a fixed "obstacle" that splits nodes into lanes stop
them crowding the same gap, as a pillar in front of an exit does for people?
(December 2026; Ceri's idea from evacuation experiments.)

The evacuation finding (Helbing et al. 2000, simulation; Yanagisawa et al.
2009, experiment; Zuriguel et al. 2014/2016, grains, sheep, people): a
well-placed obstacle near an exit can raise the flow, because fewer people
arrive at the exit at the same moment, so fewer jam. Placement matters: too
close and it just narrows the exit.

Sharding analogue: under V6+V4, every node whose sibling half contains a
short sector sees it at the same time and grows into it. That crowding is
the suspected cause of the pile-up (the busiest 10% of nodes holding about
90% of all data; unexplained_numbers.md U1). V7 fixes it with messages (an
announced queue). The obstacle is the message-free version: each node gets
a fixed lane from its id, and lane k waits k extra persistence periods
before acting. No messages, no coordination, just a static split.

Here the lane delay scales the node's persistence for both grows and
shrinks (the `_persistence_lag` hook), so it thins the crowd at both doors.
Critical repairs and the small-network clamp are not delayed.

Arms (N = 100, R = 5, ring 512, clamp 2, 40% killed at t = 2500):
  V6+V4 with lanes K = 1 (no obstacle), 2, 4; and V7+V4 for reference.

Usage: python sim/obstacle_lanes.py [--seeds N] [--procs P] [--n N]
Output: results/obstacle_lanes.md, results/obstacle_lanes.jsonl
"""
from __future__ import annotations
import argparse, json, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world
from fly_vs_v7 import ALONG, V7ARM, RESULTS_DIR
from repair_v7 import R7S, top_share
from ext_common import settle_tick
from v6_study import SEED_BASE

STORM_AT, TICKS = 2500, 4000
ARMS = (("V6+V4", 1), ("V6+V4", 2), ("V6+V4", 4), ("V7+V4", 1))


class LaneSim(R7S):
    """Each node waits (1 + lane) times its usual persistence, lane = id % K."""

    def __init__(self, *a, lanes=1, **kw):
        super().__init__(*a, **kw)
        self.lanes = lanes

    def _persistence_lag(self, a):
        return a.lag * (1 + a.aid % self.lanes)


def run(args):
    n, rule, lanes, seed = args
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2)
    ini, ev, jo = make_world(cfg, TICKS, storm_at=STORM_AT, storm_frac=0.40)
    sim = LaneSim(cfg, ALONG if rule == "V6+V4" else V7ARM, ev, ini, jo,
                  repair=True, lanes=lanes)
    stored = top_pre = None
    grows_pre = 0
    for t in range(TICKS):
        if t == STORM_AT - 1:
            sizes = [1 << a.level for a in sim.agents if a.alive]
            stored, top_pre = int(sum(sizes)), top_share(sizes)
            sync_pre = sim.sync_cost
        sim.step()
    sizes = [1 << a.level for a in sim.agents if a.alive]
    m = sim.m
    after = np.array(m.held_zero)[STORM_AT:]
    ua = (np.array(m.frac_under) * cfg.sectors)[STORM_AT:]
    unz = np.nonzero(ua)[0]
    back = None if len(unz) and unz[-1] == len(ua) - 1 else \
        (int(unz[-1]) + 1 if len(unz) else 0)
    st = settle_tick(m.resizes, 0, rate=n / 200)
    return dict(n=n, rule=rule, lanes=lanes, seed=seed,
                loss=bool(after.max() > 0),
                startup=st if st is not None and st < STORM_AT else None,
                stored=stored, top_pre=top_pre,
                stored_end=int(sum(sizes)), top_end=top_share(sizes),
                copied_pre=sync_pre, copied_after=sim.sync_cost - sync_pre,
                back=back)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--n", type=int, default=100)
    a = ap.parse_args()
    work = [(a.n, r, k, SEED_BASE + i) for r, k in ARMS
            for i in range(a.seeds)]
    with Pool(a.procs) as pool:
        rows = pool.map(run, work)
    with open(os.path.join(RESULTS_DIR, "obstacle_lanes.jsonl"), "w") as fh:
        for x in rows:
            fh.write(json.dumps(x) + "\n")
    med = lambda v: float(np.median(v)) if v else float("nan")
    L = [f"# Obstacle lanes ({a.seeds} seeds per row; N = {a.n}; R = 5; "
         f"ring 512; clamp 2; 40% killed at t = {STORM_AT}; run to {TICKS})",
         "",
         "| rule | lanes | start-up settle (median; settled) | stored before "
         "kill | busiest 10% hold (before kill) | stored at end | busiest 10% "
         "(end) | copied before kill | copied after | back at R (median) | "
         "runs losing data |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r, k in ARMS:
        c = [x for x in rows if x["rule"] == r and x["lanes"] == k]
        su = [x["startup"] for x in c if x["startup"] is not None]
        bk = [x["back"] for x in c if x["back"] is not None]
        mean = lambda key: np.mean([x[key] for x in c])
        L.append(f"| {r} | {k} | {med(su):.0f} ({len(su)}/{len(c)}) | "
                 f"{mean('stored'):,.0f} | {mean('top_pre'):.0%} | "
                 f"{mean('stored_end'):,.0f} | {mean('top_end'):.0%} | "
                 f"{mean('copied_pre'):,.0f} | {mean('copied_after'):,.0f} | "
                 f"{med(bk):.0f} ({len(bk)}/{len(c)}) | "
                 f"{sum(x['loss'] for x in c)} |")
    md = os.path.join(RESULTS_DIR, "obstacle_lanes.md")
    open(md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
