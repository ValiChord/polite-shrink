"""
obstacle_equal_storage — compare lanes and no lanes at about equal storage.
Lanes at R = 5 stored ~20% less than no lanes and lost data in 10-15/150
runs against 1/150 (obstacle_loss_check.md). Here lanes run at R = 6; the
question is whether they then store no more than no lanes at R = 5 (3,846
cells held before the kill, obstacle_doors.md) and lose no more data
(1/150). Same seeds 0..149, N = 200, 40% killed at t = 2500.

Usage: python sim/obstacle_equal_storage.py [--seeds 150] [--procs 2]
Output: results/obstacle_equal_storage.md, .jsonl
"""
import argparse, json, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world
from fly_vs_v7 import ALONG, RESULTS_DIR
from repair_v7 import top_share
from v6_study import SEED_BASE
from obstacle_doors import DoorSim, STORM_AT, TICKS

N = 200
ARMS = ((6, 4, "both"),)  # shrink-only at R = 6 stored 4,933 on seed 0: not equal storage


def run(args):
    r, k, door, seed = args
    cfg = replace(Config(seed=seed), n_agents=N, clamp_min_peers=2,
                  redundancy=r)
    ini, ev, jo = make_world(cfg, TICKS, storm_at=STORM_AT, storm_frac=0.40)
    sim = DoorSim(cfg, ALONG, ev, ini, jo, lanes=k, door=door)
    for t in range(TICKS):
        if t == STORM_AT - 1:
            sizes = [1 << a.level for a in sim.agents if a.alive]
            stored, top = int(sum(sizes)), top_share(sizes)
            copied = sim.sync_cost
        sim.step()
    m = sim.m
    after = np.array(m.held_zero)[STORM_AT:]
    ua = (np.array(m.frac_under) * cfg.sectors)[STORM_AT:]
    unz = np.nonzero(ua)[0]
    back = None if len(unz) and unz[-1] == len(ua) - 1 else \
        (int(unz[-1]) + 1 if len(unz) else 0)
    return dict(r=r, lanes=k, door=door, seed=seed, stored=stored, top=top,
                copied_pre=copied, copied_after=sim.sync_cost - copied,
                back=back, loss=bool(after.max() > 0),
                loss_at_kill=bool(after[0] > 0),
                floor_pre=int(m.held_floor[STORM_AT - 1]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=150)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    work = [(r, k, d, SEED_BASE + i) for r, k, d in ARMS
            for i in range(a.seeds)]
    with Pool(a.procs) as p:
        rows = p.map(run, work)
    with open(os.path.join(RESULTS_DIR, "obstacle_equal_storage.jsonl"),
              "w") as fh:
        for x in rows:
            fh.write(json.dumps(x) + "\n")
    base = [json.loads(l) for l in
            open(os.path.join(RESULTS_DIR, "obstacle_doors.jsonl"))]
    base = [x for x in base if x["n"] == N and x["rule"] == "V6+V4"
            and x["lanes"] == 1]
    lc = [json.loads(l) for l in
          open(os.path.join(RESULTS_DIR, "obstacle_loss_check.jsonl"))]
    base_loss = sum(x["loss"] for x in base) + sum(
        x["loss"] for x in lc if x["lanes"] == 1)
    med = lambda v: float(np.median(v)) if v else float("nan")
    L = [f"# Obstacle lanes at equal storage (N = {N}, V6+V4, 40% killed at "
         f"t = {STORM_AT}, {a.seeds} seeds)", "",
         "| R | lanes | door | stored before kill | busiest 10% | copied "
         "before kill | copied after | back at R (median) | runs losing "
         "data | at kill |",
         "|---|---|---|---|---|---|---|---|---|---|",
         f"| 5 | 1 | - | {np.mean([x['stored'] for x in base]):,.0f} (30 "
         f"seeds) | {np.mean([x['top_pre'] for x in base]):.0%} | "
         f"{np.mean([x['copied_pre'] for x in base]):,.0f} | "
         f"{np.mean([x['copied_after'] for x in base]):,.0f} | "
         f"{med([x['back'] for x in base if x['back'] is not None]):.0f} | "
         f"{base_loss}/{len(base) + sum(x['lanes'] == 1 for x in lc)} | - |"]
    for r, k, d in ARMS:
        c = [x for x in rows if x["r"] == r and x["lanes"] == k
             and x["door"] == d]
        L.append(f"| {r} | {k} | {d} | "
                 f"{np.mean([x['stored'] for x in c]):,.0f} | "
                 f"{np.mean([x['top'] for x in c]):.0%} | "
                 f"{np.mean([x['copied_pre'] for x in c]):,.0f} | "
                 f"{np.mean([x['copied_after'] for x in c]):,.0f} | "
                 f"{med([x['back'] for x in c if x['back'] is not None]):.0f}"
                 f" | {sum(x['loss'] for x in c)}/{len(c)} | "
                 f"{sum(x['loss_at_kill'] for x in c)} |")
    open(os.path.join(RESULTS_DIR, "obstacle_equal_storage.md"), "w",
         encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
