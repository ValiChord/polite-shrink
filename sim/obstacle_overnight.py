"""
obstacle_overnight — firm up the equal-storage comparison (overnight run).

Arms (N = 200, V6+V4, 40% killed at t = 2500):
  none: no lanes, R = 5 (today)
  lanes: 4 lanes on both doors, R = 6 (about the same storage)
New seeds 150..599, adding to seeds 0..149 already run for losses
(obstacle_loss_check / obstacle_doors for none, obstacle_equal_storage for
lanes), so 600 per arm for data loss.

Also measures recovery like for like: after the kill, sector-ticks with
fewer than 5 live copies, and ticks until no sector is below 5 (whatever
the arm's own target).

Usage: python sim/obstacle_overnight.py [--from 150] [--to 600] [--procs 2]
Output: results/obstacle_overnight.md, .jsonl
"""
import argparse, json, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world
from fly_vs_v7 import ALONG, RESULTS_DIR
from v6_study import SEED_BASE
from obstacle_doors import DoorSim, STORM_AT, TICKS

N, FLOOR = 200, 5
ARMS = {"none": (5, 1, None), "lanes": (6, 4, "both")}


def run(args):
    arm, seed = args
    r, k, door = ARMS[arm]
    cfg = replace(Config(seed=seed), n_agents=N, clamp_min_peers=2,
                  redundancy=r)
    ini, ev, jo = make_world(cfg, TICKS, storm_at=STORM_AT, storm_frac=0.40)
    sim = DoorSim(cfg, ALONG, ev, ini, jo, lanes=k, door=door)
    below = []
    stored = None
    for t in range(TICKS):
        if t == STORM_AT - 1:
            stored = int(sum(1 << a.level for a in sim.agents if a.alive))
        sim.step()
        if t >= STORM_AT:
            below.append(int((sim._last_held < FLOOR).sum()))
    below = np.array(below)
    nz = np.nonzero(below)[0]
    back5 = None if len(nz) and nz[-1] == len(below) - 1 else \
        (int(nz[-1]) + 1 if len(nz) else 0)
    after = np.array(sim.m.held_zero)[STORM_AT:]
    return dict(arm=arm, seed=seed, stored=stored,
                loss=bool(after.max() > 0), loss_at_kill=bool(after[0] > 0),
                below5_sector_ticks=int(below.sum()), back_to_5=back5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="lo", type=int, default=150)
    ap.add_argument("--to", dest="hi", type=int, default=600)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    work = [(arm, SEED_BASE + i) for i in range(a.lo, a.hi) for arm in ARMS]
    out = os.path.join(RESULTS_DIR, "obstacle_overnight.jsonl")
    rows = []
    with Pool(a.procs) as p, open(out, "w") as fh:
        # Written as they finish, so a crash keeps what was done.
        for x in p.imap_unordered(run, work):
            rows.append(x)
            fh.write(json.dumps(x) + "\n")
            fh.flush()
    J = lambda f: [json.loads(l) for l in open(os.path.join(RESULTS_DIR, f))]
    prior = {
        "none": sum(x["loss"] for x in J("obstacle_doors.jsonl")
                    if x["n"] == N and x["rule"] == "V6+V4"
                    and x["lanes"] == 1)
        + sum(x["loss"] for x in J("obstacle_loss_check.jsonl")
              if x["lanes"] == 1),
        "lanes": sum(x["loss"] for x in J("obstacle_equal_storage.jsonl")),
    }
    med = lambda v: float(np.median(v)) if v else float("nan")
    L = [f"# Obstacle lanes overnight (N = {N}, V6+V4, 40% killed at "
         f"t = {STORM_AT}; seeds {a.lo}..{a.hi - 1}, plus 0..149 for losses)",
         "", "| arm | R | stored before kill | runs losing data (new) | "
         "all seeds | sector-ticks below 5 after kill (mean) | ticks until "
         "none below 5 (median; 90th pct) |",
         "|---|---|---|---|---|---|---|"]
    for arm, (r, k, d) in ARMS.items():
        c = [x for x in rows if x["arm"] == arm]
        lost = sum(x["loss"] for x in c)
        b5 = [x["back_to_5"] for x in c if x["back_to_5"] is not None]
        L.append(f"| {arm} | {r} | {np.mean([x['stored'] for x in c]):,.0f}"
                 f" | {lost}/{len(c)} | {lost + prior[arm]}/{len(c) + 150} | "
                 f"{np.mean([x['below5_sector_ticks'] for x in c]):,.0f} | "
                 f"{med(b5):.0f}; {np.percentile(b5, 90):.0f} |")
    open(os.path.join(RESULTS_DIR, "obstacle_overnight.md"), "w",
         encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
