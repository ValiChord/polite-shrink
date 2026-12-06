"""Lead 1 from the OpenAI screen (result 175, Talagrand's expectation
thresholds): does the fractional expectation threshold of a layout's loss
event rank layouts by their measured die-off loss better than what we use now
(number of minimal holder groups; first moment mu = sum q^|g|)?

Loss event: a random set of dead players contains every holder of some cell,
i.e. contains some minimal holder group g. Increasing property, minimal
elements = the groups.

Fractional expectation threshold q_f: the largest p for which there are
weights w_S >= 0 on sets S with sum_{S subset of g} w_S >= 1 for every group
g, and sum_S w_S p^|S| <= 1/2. Using only S = the groups themselves gives
mu(p) <= 1/2, so q_f >= the first-moment threshold; it is strictly larger
only when covering by shared SUBSETS of groups is cheaper, i.e. when groups
overlap heavily. Park-Pham (2022) / Talagrand: the true threshold p_c is
within a factor O(log max|g|) of q_f.

Also reports cover(0.4), the LP's minimum cost at p = 0.4 (compare with
mu(0.4)), and where 2000 random 40% kills put the measured loss.

Run from polite-shrink/sim:  python ../docs/cross_field_scan/expectation_threshold_check.py
"""
import sys, itertools, numpy as np
from dataclasses import replace
from multiprocessing import Pool
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
sys.path.insert(0, '.')
sys.path.insert(0, '../docs/cross_field_scan')
from polite_shrink import Config, make_world
from fly_vs_v7 import build, STORM_AT
from fly_frontier import layout
from v6_study import SCEN_B, SEED_BASE, TICKS
from janson_check import groups_of


def cover_lp(gs):
    """Variables: every nonempty subset of every group. Returns a function
    p -> minimum cover cost."""
    idx = {}
    rows, cols = [], []
    for gi, g in enumerate(gs):
        g = sorted(g)
        for k in range(1, len(g) + 1):
            for S in itertools.combinations(g, k):
                j = idx.setdefault(S, len(idx))
                rows.append(gi); cols.append(j)
    sizes = np.array([len(S) for S in idx], float)
    # constraint: -A w <= -1
    A = coo_matrix((-np.ones(len(rows)), (rows, cols)), shape=(len(gs), len(idx))).tocsr()
    b = -np.ones(len(gs))

    def cost(p):
        r = linprog(p ** sizes, A_ub=A, b_ub=b, bounds=(0, None), method="highs")
        assert r.status == 0, r.message
        return r.fun
    return cost, len(idx)


def threshold(f, lo=1e-4, hi=0.9999, it=30):
    """Largest p with f(p) <= 1/2 (f increasing in p)."""
    if f(hi) <= 0.5:
        return hi
    for _ in range(it):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) <= 0.5 else (lo, mid)
    return lo


def run(a):
    rule, R, seed = a
    cfg = replace(Config(seed=seed), redundancy=R)
    ini, ev, jo = make_world(cfg, TICKS, **SCEN_B["storm40"])
    sim = build(rule, cfg, ev, ini, jo); sim.run(STORM_AT - 1)
    M = layout(sim); n = M.shape[0]; gs = groups_of(M)
    mu = lambda p: sum(p ** len(g) for g in gs)
    cost, nvars = cover_lp(gs)
    rng = np.random.default_rng(seed + 77)
    k = int(0.4 * n); lost = 0
    for _ in range(2000):
        d = np.zeros(n, bool); d[rng.choice(n, k, replace=False)] = True
        lost += any(d[list(g)].all() for g in gs)
    return dict(rule=rule, R=R, seed=seed, groups=len(gs),
                min_size=min(len(g) for g in gs), stored=int(M.sum()),
                loss=lost / 2000, mu04=mu(0.4), cover04=cost(0.4),
                q1=threshold(mu), qf=threshold(cost), nvars=nvars)


def spearman(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


if __name__ == "__main__":
    cases = [("V6+alongside", 5), ("V7", 5), ("V7", 8), ("Fly", 5)]
    with Pool(3) as pool:
        res = pool.map(run, [(r, R, SEED_BASE + i) for r, R in cases for i in range(10)])
    print("rule         R | stored | groups | loss@40% | mu(0.4) | cover(0.4) | q1 (first moment) | q_f | cover<mu?")
    for r, R in cases:
        c = [x for x in res if x["rule"] == r and x["R"] == R]
        m = lambda k: np.mean([x[k] for x in c])
        better = sum(x["cover04"] < x["mu04"] * 0.999 for x in c)
        print(f"{r:12s} {R} | {m('stored'):6.0f} | {m('groups'):6.1f} | {100*m('loss'):6.1f}% | "
              f"{m('mu04'):7.3f} | {m('cover04'):7.3f} | {m('q1'):.3f} | {m('qf'):.3f} | {better}/10")
    loss = [x["loss"] for x in res]
    print("\nSpearman rank correlation with measured loss, all 40 layouts:")
    for k, sign in (("groups", 1), ("mu04", 1), ("cover04", 1), ("q1", -1), ("qf", -1)):
        print(f"  {k:8s} {sign * spearman([x[k] for x in res], loss):+.3f}")
    fly = [x for x in res if x["rule"] == "Fly"]; alo = [x for x in res if x["rule"] == "V6+alongside"]
    print("\nFly vs default (alongside), means:")
    for k in ("loss", "groups", "mu04", "cover04", "q1", "qf"):
        print(f"  {k:8s} Fly {np.mean([x[k] for x in fly]):.4f}   default {np.mean([x[k] for x in alo]):.4f}")
