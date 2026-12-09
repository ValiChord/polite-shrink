"""
obstacle_loss_check — at N = 200, do shrink-door or both-door lanes lose
data more often than no lanes? obstacle_doors.py gave 4/30 runs each against
0/30. Adds seeds 30..149 to those 30 (150 per arm), and records when each
loss happened (at the kill tick or later, during repair) and the thinnest
held count just before the kill (losses at the kill need a range at R).

Usage: python sim/obstacle_loss_check.py [--from 30] [--to 150] [--procs 2]
Output: results/obstacle_loss_check.md, .jsonl
"""
import argparse, json, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world
from fly_vs_v7 import ALONG, RESULTS_DIR
from v6_study import SEED_BASE
from obstacle_doors import DoorSim, STORM_AT, TICKS

N = 200
ARMS = ((1, None), (4, "shrink"), (4, "both"))


def run(args):
    k, door, seed = args
    cfg = replace(Config(seed=seed), n_agents=N, clamp_min_peers=2)
    ini, ev, jo = make_world(cfg, TICKS, storm_at=STORM_AT, storm_frac=0.40)
    sim = DoorSim(cfg, ALONG, ev, ini, jo, lanes=k, door=door)
    for _ in range(TICKS):
        sim.step()
    hz = np.array(sim.m.held_zero)
    after = hz[STORM_AT:]
    floor_pre = int(sim.m.held_floor[STORM_AT - 1])
    return dict(lanes=k, door=door, seed=seed, loss=bool(after.max() > 0),
                loss_at_kill=bool(after[0] > 0),
                loss_later=bool(after.max() > after[0]),
                floor_pre=floor_pre)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="lo", type=int, default=30)
    ap.add_argument("--to", dest="hi", type=int, default=150)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    work = [(k, d, SEED_BASE + i) for k, d in ARMS for i in range(a.lo, a.hi)]
    with Pool(a.procs) as p:
        rows = p.map(run, work)
    with open(os.path.join(RESULTS_DIR, "obstacle_loss_check.jsonl"), "w") as fh:
        for x in rows:
            fh.write(json.dumps(x) + "\n")
    old = [json.loads(l) for l in
           open(os.path.join(RESULTS_DIR, "obstacle_doors.jsonl"))]
    old = [x for x in old if x["n"] == N and x["rule"] == "V6+V4"]
    L = [f"# Obstacle lanes, data loss at N = {N} (V6+V4, R = 5, 40% killed "
         f"at t = {STORM_AT})", "",
         f"New seeds {a.lo}..{a.hi - 1}; 'all' adds seeds 0..29 from "
         "obstacle_doors.jsonl (loss only).", "",
         "| lanes | door | runs losing data, new seeds | at kill / later | "
         "thinnest range at R before kill (runs) | all seeds |",
         "|---|---|---|---|---|---|"]
    for k, d in ARMS:
        c = [x for x in rows if x["lanes"] == k and x["door"] == d]
        o = [x for x in old if x["lanes"] == k and x["door"] == d]
        lost = sum(x["loss"] for x in c)
        L.append(f"| {k} | {d or '-'} | {lost}/{len(c)} | "
                 f"{sum(x['loss_at_kill'] for x in c)} / "
                 f"{sum(x['loss_later'] for x in c)} | "
                 f"{sum(x['floor_pre'] <= 5 for x in c)} | "
                 f"{lost + sum(x['loss'] for x in o)}/{len(c) + len(o)} |")
    open(os.path.join(RESULTS_DIR, "obstacle_loss_check.md"), "w",
         encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
