"""Janson check: does the Janson inequality bracket the measured mass-loss
chance from the layout alone? Reuses fly_frontier's layout and minimal groups.
Run from polite-shrink/sim. Approximates a k-of-n kill by independent deaths
with q = k/n (the inequality needs independence)."""
import sys, numpy as np
from dataclasses import replace
from multiprocessing import Pool
sys.path.insert(0, '.')
from polite_shrink import Config, make_world
from fly_vs_v7 import build, STORM_AT
from fly_frontier import layout
from v6_study import SCEN_B, SEED_BASE, TICKS

def groups_of(M):
    cols = {}
    for j in range(M.shape[1]):
        cols.setdefault(M[:, j].tobytes(), np.nonzero(M[:, j])[0])
    gs = list(cols.values())
    bits = [sum(1 << int(i) for i in g) for g in gs]
    keep = []
    for i in sorted(range(len(gs)), key=lambda i: len(gs[i])):
        if not any(bits[j] & bits[i] == bits[j] for j in keep):
            keep.append(i)
    return [set(map(int, gs[i])) for i in keep]

def run(a):
    rule, R, seed = a
    cfg = replace(Config(seed=seed), redundancy=R)
    ini, ev, jo = make_world(cfg, TICKS, **SCEN_B["storm40"])
    sim = build(rule, cfg, ev, ini, jo); sim.run(STORM_AT - 1)
    M = layout(sim); n = M.shape[0]; gs = groups_of(M)
    rng = np.random.default_rng(seed + 77); out = []
    for f in (0.3, 0.4, 0.5):
        q = f; k = int(f * n)
        p = [q ** len(g) for g in gs]
        mu = sum(p)
        delta = sum(q ** len(gs[i] | gs[j]) for i in range(len(gs)) for j in range(len(gs))
                    if i != j and gs[i] & gs[j])
        harris = 1 - np.prod([1 - x for x in p])          # upper bound on loss
        janson = 1 - np.exp(-mu + delta / 2)               # lower bound on loss
        lost = 0
        for _ in range(2000):
            d = np.zeros(n, bool); d[rng.choice(n, k, replace=False)] = True
            lost += any(d[list(g)].all() for g in gs)
        out.append((f, lost / 2000, max(janson, 0), harris))
    return rule, R, out

if __name__ == "__main__":
    cases = [("V6+alongside", 5), ("V7", 5), ("V7", 8), ("Fly", 5)]
    with Pool(3) as p:
        res = p.map(run, [(r, R, SEED_BASE + i) for r, R in cases for i in range(10)])
    print("rule R kill | measured | Janson lower | Harris upper | inside?")
    for r, R in cases:
        for fi, f in enumerate((0.3, 0.4, 0.5)):
            c = [x[2][fi] for x in res if x[0] == r and x[1] == R]
            m, lo, hi = (np.mean([y[i] for y in c]) for i in (1, 2, 3))
            ins = sum(y[2] - 0.02 <= y[1] <= y[3] + 0.02 for y in c)
            print(f"{r:12s} {R} {f:.0%} | {100*m:5.1f}% | {100*lo:5.1f}% | {100*hi:5.1f}% | {ins}/10")
