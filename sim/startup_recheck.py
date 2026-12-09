"""Re-measure start-up for obstacle_doors arms with a measure that cannot be
fooled by an early quiet period: first tick where mean block level is within
0.25 of its value just before the kill, then 300 quiet ticks (settle_tick)."""
import json, os, sys
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world
from fly_vs_v7 import ALONG, V7ARM, RESULTS_DIR
from ext_common import settle_tick
from v6_study import SEED_BASE
from obstacle_doors import DoorSim, STORM_AT

ARMS = [("V6+V4", 1, None), ("V6+V4", 4, "both"), ("V6+V4", 4, "grow"),
        ("V6+V4", 4, "shrink"), ("V6+V4", 8, "both"), ("V6+V4", 8, "grow"),
        ("V6+V4", 8, "shrink"), ("V7+V4", 1, None)]

def run(args):
    n, rule, k, door, seed = args
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2)
    ini, ev, jo = make_world(cfg, 4000, storm_at=STORM_AT, storm_frac=0.40)
    sim = DoorSim(cfg, ALONG if rule == "V6+V4" else V7ARM, ev, ini, jo,
                  lanes=k, door=door)
    for _ in range(STORM_AT):
        sim.step()
    ml = np.array(sim.m.mean_level)
    t0 = int(np.argmax(ml <= ml[-1] + 0.25))
    old = settle_tick(sim.m.resizes, 0, rate=n / 200)
    new = settle_tick(sim.m.resizes, t0, rate=n / 200)
    return dict(rule=rule, lanes=k, door=door, seed=seed, t_level=t0,
                old=old, new=new)

if __name__ == "__main__":
    seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    work = [(100, r, k, d, SEED_BASE + i) for r, k, d in ARMS for i in range(seeds)]
    with Pool(2) as p:
        rows = p.map(run, work)
    with open(os.path.join(RESULTS_DIR, "startup_recheck.jsonl"), "w") as fh:
        for x in rows: fh.write(json.dumps(x) + "\n")
    med = lambda v: float(np.median([x for x in v if x is not None])) if any(x is not None for x in v) else float('nan')
    L = [f"# Start-up re-measured (N = 100, {seeds} seeds; ticks, median)", "",
         "| rule | lanes | door | old measure | reaches final size (level within 0.25) | new measure (settled after that) | settled before kill |",
         "|---|---|---|---|---|---|---|"]
    for r, k, d in ARMS:
        c = [x for x in rows if x["rule"] == r and x["lanes"] == k and x["door"] == d]
        L.append(f"| {r} | {k} | {d or '-'} | {med([x['old'] for x in c]):.0f} | "
                 f"{med([x['t_level'] for x in c]):.0f} | {med([x['new'] for x in c]):.0f} | "
                 f"{sum(x['new'] is not None for x in c)}/{len(c)} |")
    open(os.path.join(RESULTS_DIR, "startup_recheck.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
