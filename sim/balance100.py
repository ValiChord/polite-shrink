"""
balance100 — does the simulator also end up lopsided at 100 nodes?

The kitsune2 code at 100 nodes settled with the busiest 10% of nodes holding
60-97% of all copies and a typical node holding 1 sector; at 50 nodes 19-37%.
The simulator already starts every node with a full arc, all at once. This
measures, with no deaths, the busiest 10%'s share and the median node's
sectors at several times, at N = 50, 100, 200, for V6+V4 (R = 5) and V6r+V4
(R = 6), 4 seeds each.
"""
import sys
from dataclasses import replace
import numpy as np
import league_cost  # noqa: F401  (stands in for matplotlib if missing)
from polite_shrink import Config, make_world
from fly_vs_v7 import ALONG
import three_rules as tr
from repair_v7 import top_share

TIMES = (600, 1200, 2400)


def one(n, kind, r, seed):
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2, redundancy=r)
    ini, ev, jo = make_world(cfg, max(TIMES) + 1)
    sim = tr.TriSim(cfg, ALONG, ev, ini, jo, mode=None)
    sim.real = kind == "real"
    out = {}
    for t in range(max(TIMES) + 1):
        sim.step()
        if t in TIMES:
            sizes = [1 << a.level for a in sim.agents if a.alive]
            out[t] = (top_share(sizes), float(np.median(sizes)), sum(sizes))
    return out


def main():
    rules = {"V6+V4 R5": ("v6", 5), "V6r+V4 R6": ("real", 6)}
    seeds = [int(s) for s in sys.argv[1:]] or [1, 2, 3, 4]
    print("| N | rule | t | busiest 10% hold | median node (sectors) | stored |")
    print("|---|---|---|---|---|---|")
    for n in (50, 100, 200):
        for name, (kind, r) in rules.items():
            res = [one(n, kind, r, s) for s in seeds]
            for t in TIMES:
                tops = [x[t][0] for x in res]
                meds = [x[t][1] for x in res]
                st = [x[t][2] for x in res]
                print(f"| {n} | {name} | {t} | {100*np.mean(tops):.0f}% "
                      f"({100*min(tops):.0f}-{100*max(tops):.0f}) | "
                      f"{np.median(meds):.0f} | {np.mean(st):,.0f} |", flush=True)


if __name__ == "__main__":
    main()
