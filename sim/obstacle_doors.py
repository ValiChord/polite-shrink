"""
obstacle_doors — follow-up to obstacle_lanes.py: which door does the lane
delay need to sit in front of (growing, shrinking, or both), how many lanes,
and does it hold at other network sizes? (December 2026)

Lane = id % K; a node in lane k needs (1 + k) times the usual persistence
before acting at the delayed door(s). Implemented by scaling grow_k and/or
shrink_k for the node's ordinary decision only: V4 expanding-ring repairs
and the small-network clamp are never delayed. The "both" door reproduces
obstacle_lanes.py exactly (same seeds, same arithmetic).

Arms:
  N = 100: grow and shrink doors at K = 4; all three doors at K = 8.
  N = 50 and 200: K = 1 (no lanes), K = 4 on each door, and V7+V4.
  (N = 100, K = 1/2/4 both and V7+V4 come from obstacle_lanes.jsonl.)

Usage: python sim/obstacle_doors.py [--seeds N] [--procs P]
Output: results/obstacle_doors.md, results/obstacle_doors.jsonl
"""
from __future__ import annotations
import argparse, json, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world
from fly_vs_v7 import V7S, ALONG, V7ARM, RESULTS_DIR
from repair_v7 import RepairMixin, top_share
from ext_common import settle_tick
from v6_study import SEED_BASE

STORM_AT, TICKS = 2500, 4000


class DoorMixin:
    """Swap in a per-lane config for the ordinary decision only."""

    def _decide(self, a):
        k = a.aid % self.lanes
        if k == 0 or self.door is None:
            return super()._decide(a)
        base = self.cfg
        self.cfg = self._lane_cfg[k]
        try:
            return super()._decide(a)
        finally:
            self.cfg = base


class DoorSim(RepairMixin, DoorMixin, V7S):
    def __init__(self, *a, lanes=1, door=None, **kw):
        super().__init__(*a, **kw)
        self.repair = True
        self.repair_acc = {}
        self.repair_grows = 0
        self.lanes, self.door = lanes, door
        c = self.cfg
        self._lane_cfg = {
            k: replace(c,
                       grow_k=c.grow_k * (1 + k) if door in ("both", "grow")
                       else c.grow_k,
                       shrink_k=c.shrink_k * (1 + k)
                       if door in ("both", "shrink") else c.shrink_k)
            for k in range(1, lanes)}


def run(args):
    n, rule, lanes, door, seed = args
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2)
    ini, ev, jo = make_world(cfg, TICKS, storm_at=STORM_AT, storm_frac=0.40)
    sim = DoorSim(cfg, ALONG if rule == "V6+V4" else V7ARM, ev, ini, jo,
                  lanes=lanes, door=door)
    stored = top_pre = None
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
    return dict(n=n, rule=rule, lanes=lanes, door=door, seed=seed,
                loss=bool(after.max() > 0),
                startup=st if st is not None and st < STORM_AT else None,
                stored=stored, top_pre=top_pre,
                stored_end=int(sum(sizes)), top_end=top_share(sizes),
                copied_pre=sync_pre, copied_after=sim.sync_cost - sync_pre,
                back=back)


def arms():
    out = [(100, "V6+V4", 4, "grow"), (100, "V6+V4", 4, "shrink")]
    out += [(100, "V6+V4", 8, d) for d in ("both", "grow", "shrink")]
    for n in (50, 200):
        out += [(n, "V6+V4", 1, None)]
        out += [(n, "V6+V4", 4, d) for d in ("both", "grow", "shrink")]
        out += [(n, "V7+V4", 1, None)]
    return out


def table(rows, seeds):
    med = lambda v: float(np.median(v)) if v else float("nan")
    L = [f"# Obstacle doors ({seeds} seeds per row; R = 5; ring 512; clamp 2; "
         f"40% killed at t = {STORM_AT}; run to {TICKS})",
         "",
         "Door: which decision the lane delay applies to. N = 100 rows marked "
         "* are from obstacle_lanes.jsonl (door 'both').",
         "",
         "| N | rule | lanes | door | start-up settle (median; settled) | "
         "stored before kill | busiest 10% (before kill) | busiest 10% (end) "
         "| copied before kill | copied after | back at R (median) | runs "
         "losing data |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    keys = sorted({(x["n"], x["rule"], x["lanes"], x["door"] or "-",
                    x.get("_old", False)) for x in rows},
                  key=lambda k: (k[0], k[1], k[2] > 1, k[2],
                                 ["-", "both", "grow", "shrink"].index(k[3])))
    for n, r, k, d, old in keys:
        c = [x for x in rows if x["n"] == n and x["rule"] == r
             and x["lanes"] == k and (x["door"] or "-") == d]
        su = [x["startup"] for x in c if x["startup"] is not None]
        bk = [x["back"] for x in c if x["back"] is not None]
        mean = lambda key: np.mean([x[key] for x in c])
        L.append(f"| {n}{'*' if old else ''} | {r} | {k} | {d} | "
                 f"{med(su):.0f} ({len(su)}/{len(c)}) | "
                 f"{mean('stored'):,.0f} | {mean('top_pre'):.0%} | "
                 f"{mean('top_end'):.0%} | {mean('copied_pre'):,.0f} | "
                 f"{mean('copied_after'):,.0f} | {med(bk):.0f} | "
                 f"{sum(x['loss'] for x in c)} |")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    work = [(n, r, k, d, SEED_BASE + i) for n, r, k, d in arms()
            for i in range(a.seeds)]
    with Pool(a.procs) as pool:
        rows = pool.map(run, work)
    with open(os.path.join(RESULTS_DIR, "obstacle_doors.jsonl"), "w") as fh:
        for x in rows:
            fh.write(json.dumps(x) + "\n")
    old = []
    with open(os.path.join(RESULTS_DIR, "obstacle_lanes.jsonl")) as fh:
        for line in fh:
            x = json.loads(line)
            x["door"] = "both" if x["lanes"] > 1 else None
            x["_old"] = True
            old.append(x)
    L = table(old + rows, a.seeds)
    md = os.path.join(RESULTS_DIR, "obstacle_doors.md")
    open(md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
