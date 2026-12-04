"""
fly_pinned — deliberate grouping: V7 plus a few pinned full-copy nodes.

fly_frontier.py showed die-off risk is set by the number of holder groups.
Spread evenly over N = 200 nodes, a given amount of storage fixes the group
count (copysets bound), and V7 already sits near that bound. V6+alongside is
safer at equal storage only because its load is concentrated: before the
storm its busiest 10% of nodes hold about 90% of the data and the busiest node
holds almost everything. That concentration is accidental there. This makes
it deliberate: k nodes are pinned (start full, never shrink; kitsune2 has a
`pinned` setting), the rest run V7. Pinned nodes die in the storm like anyone
else. Same die-off test as fly_frontier.py.

Usage: python sim/fly_pinned.py [--seeds N] [--procs P]
Output: results/fly_pinned.md
"""
from __future__ import annotations
import argparse, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world
from fly_vs_v7 import V7S, V7ARM, ALONG, STORM_AT, RESULTS_DIR
from fly_frontier import layout, analyse
from v6_study import SCEN_B, SEED_BASE, TICKS


class PinnedV7(V7S):
    def __init__(self, cfg, arm, events, initial, joins, k):
        super().__init__(cfg, arm, events, initial, joins)
        self.k = k

    def _decide(self, a):
        if a.aid < self.k:
            return                      # pinned: keep everything
        super()._decide(a)


CASES = ([("V7", 5, k) for k in (0, 2, 3, 4, 6)] + [("V7", 6, k) for k in (0, 2, 3)]
         + [("V6+alongside", 5, 0)])


def run(args):
    rule, R, k, seed = args
    cfg = replace(Config(seed=seed), redundancy=R)
    ini, ev, jo = make_world(cfg, TICKS, **SCEN_B["storm40"])
    sim = PinnedV7(cfg, V7ARM if rule == "V7" else ALONG, ev, ini, jo, k)
    sim.run(STORM_AT - 1)
    M = layout(sim)
    w = np.sort(M.sum(1))[::-1]
    sync_pre = int(sim.m.cum_sync[-1])
    sim.run(TICKS - (STORM_AT - 1))
    unpinned = np.sort([1 << a.level for a in sim.agents[k:] if a.alive])
    return {"rule": rule, "R": R, "k": k, **analyse(M, seed),
            "top10": float(w[:len(w) // 10].sum() / w.sum()),
            "median_unpinned": float(np.median(unpinned)),
            "sync": int(sim.m.cum_sync[-1]), "sync_pre": sync_pre,
            "storm40_loss": bool(np.array(sim.m.held_zero).sum() > 0)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=40)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    with Pool(a.procs) as p:
        rows = p.map(run, [(r, R, k, SEED_BASE + i) for r, R, k in CASES
                           for i in range(a.seeds)])
    L = ["# V7 with pinned full-copy nodes", "",
         f"{a.seeds} seeds (from {SEED_BASE}), N = 200, storm40 world; pinned nodes "
         "are ids 0..k-1 (start full, never shrink) and die at random like the "
         "rest. Risk = chance a random die-off of that size loses data (2000 "
         "draws per layout, t = 1499).", "",
         "| rule | R | pinned | stored | busiest 10% hold | median other node | "
         "groups | risk 30% | risk 40% | risk 50% | re-fetch | storm40 runs lost |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r, R, k in CASES:
        c = [x for x in rows if x["rule"] == r and x["R"] == R and x["k"] == k]
        mu = lambda f: float(np.mean([x[f] for x in c]))
        L.append(f"| {r} | {R} | {k} | {mu('stored'):,.0f} | {100*mu('top10'):.0f}% | "
                 f"{mu('median_unpinned'):.0f} | {mu('groups'):.0f} | "
                 f"{100*mu('risk_30'):.1f}% | {100*mu('risk_40'):.1f}% | "
                 f"{100*mu('risk_50'):.1f}% | {mu('sync'):,.0f} | "
                 f"{sum(x['storm40_loss'] for x in c)}/{len(c)} |")
    md = os.path.join(RESULTS_DIR, "fly_pinned.md")
    open(md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
