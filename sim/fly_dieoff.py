"""fly_dieoff: take each rule's layout just before the storm (t = 1499, storm40
world, 100 seeds) and apply 2000 random 40% die-offs to it. Removes the luck of
which nodes the one scripted storm happens to kill. Run from sim/."""
import sys
sys.path.insert(0, ".")
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world, block
from fly_vs_v7 import build, STORM_AT
from v6_study import SCEN_B, SEED_BASE

KILLS = 2000
def one(a):
    rule, R, seed = a
    cfg = replace(Config(seed=seed), redundancy=R)
    ini, ev, jo = make_world(cfg, 3000, **SCEN_B["storm40"])
    sim = build(rule, cfg, ev, ini, jo)
    sim.run(STORM_AT - 1)
    live = [x for x in sim.agents if x.alive]
    M = np.zeros((len(live), cfg.sectors), bool)
    for i, x in enumerate(live):
        s, e = block(x.home, x.level, cfg.log2s); M[i, s:e] = True
    rng = np.random.default_rng(seed)
    k = int(0.4 * len(live)); lost = 0
    for _ in range(KILLS):
        alive = np.ones(len(live), bool); alive[rng.choice(len(live), k, replace=False)] = False
        lost += bool((M[alive].sum(0) == 0).any())
    return rule, R, lost / KILLS

if __name__ == "__main__":
    cases = [("V6+alongside", 5), ("Fly", 5), ("Fly", 6), ("V7", 5), ("V7", 6), ("V6", 5)]
    work = [(r, R, SEED_BASE + i) for r, R in cases for i in range(100)]
    with Pool(3) as pool:
        res = pool.map(one, work)
    for r, R in cases:
        c = [x[2] for x in res if x[0] == r and x[1] == R]
        print(f"{r} R={R}: chance a random 40% die-off loses data = {100*np.mean(c):.1f}%")
