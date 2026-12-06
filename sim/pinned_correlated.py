"""
pinned_correlated — do pinned full-copy nodes still help when failures are
correlated?

fly_pinned.py found V7 R5 + 6 pinned nodes beats the kitsune2 default against
a RANDOM 40% die-off. Real mass failures are rarely random: a hosting
provider, region or data centre goes down and takes every node on it. Model:
every node runs on one of P providers; a die-off takes out whole providers
(P = 10: 4 of them; P = 5: 2 of them; about 40% of nodes either way).
Ordinary nodes are spread over providers at random. Pinned nodes are placed
three ways:

  random    like everyone else
  together  all on one provider (one operator, one cloud account)
  spread    one per provider, round robin (a deliberate placement policy)

For each layout at t = 1499 (storm40 world, as fly_frontier.py) we draw
DRAWS provider assignments and failures, and record the chance that any data
is lost and, when it is, how much (sectors with no surviving copy, of 512).
The random 40% die-off is kept as a reference column.

Usage: python sim/pinned_correlated.py [--seeds N] [--procs P]
Output: results/pinned_correlated.md
"""
from __future__ import annotations
import argparse
import os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, block, make_world
from fly_vs_v7 import V7ARM, ALONG, STORM_AT, RESULTS_DIR
from fly_pinned import PinnedV7
from v6_study import SCEN_B, SEED_BASE, TICKS

DRAWS = 2000
CASES = [("V6+alongside", 5, 0, "-"), ("V7", 8, 0, "-"), ("V7", 5, 0, "-")] + [
    ("V7", 5, k, pl) for k in (4, 6, 10) for pl in ("random", "together", "spread")]
PROVIDERS = [(10, 4), (5, 2)]


def layout(sim):
    live = [a for a in sim.agents if a.alive]
    M = np.zeros((len(live), sim.cfg.sectors), bool)
    for i, a in enumerate(live):
        s, e = block(a.home, a.level, sim.cfg.log2s)
        M[i, s:e] = True
    pinned = np.array([a.aid < sim.k for a in live])
    return M, pinned


def run(args):
    rule, R, k, place, seed = args
    cfg = replace(Config(seed=seed), redundancy=R)
    ini, ev, jo = make_world(cfg, TICKS, **SCEN_B["storm40"])
    sim = PinnedV7(cfg, V7ARM if rule == "V7" else ALONG, ev, ini, jo, k)
    sim.run(STORM_AT - 1)
    M, pinned = layout(sim)
    n = len(M)
    rng = np.random.default_rng(seed + 4242)
    out = {"rule": rule, "R": R, "k": k, "place": place, "seed": seed,
           "stored": int(M.sum())}

    def tally(dead_rows, key):
        lost = np.array([int((M[~d].sum(0) == 0).sum()) for d in dead_rows])
        out[f"risk_{key}"] = float((lost > 0).mean())
        out[f"lostsum_{key}"] = int(lost.sum())
        out[f"lostn_{key}"] = int((lost > 0).sum())

    # reference: random 40% of nodes
    k40 = int(0.4 * n)
    rows = []
    for _ in range(DRAWS):
        d = np.zeros(n, bool); d[rng.choice(n, k40, replace=False)] = True
        rows.append(d)
    tally(rows, "random40")
    pin_idx = np.nonzero(pinned)[0]
    for P, kill in PROVIDERS:
        rows = []
        for _ in range(DRAWS):
            prov = rng.integers(0, P, n)
            if place == "together":
                prov[pin_idx] = rng.integers(0, P)
            elif place == "spread":
                prov[pin_idx] = (np.arange(len(pin_idx)) + rng.integers(0, P)) % P
            down = rng.choice(P, kill, replace=False)
            rows.append(np.isin(prov, down))
        tally(rows, f"p{P}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=40)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    with Pool(a.procs) as p:
        res = p.map(run, [(*c, SEED_BASE + i) for c in CASES for i in range(a.seeds)])
    L = ["# Pinned nodes under correlated failures", "",
         f"{a.seeds} seeds (from {SEED_BASE}), N = 200, layout at t = {STORM_AT - 1} "
         f"in the storm40 world, {DRAWS} failure draws per layout. 'chance' = "
         "chance the failure loses any data; 'size' = sectors lost (of 512) when "
         "it does. Provider failures: P = 10 providers with 4 down, or P = 5 with "
         "2 down (about 40% of nodes either way). Ordinary nodes sit on random "
         "providers.", "",
         "| rule | R | pinned | placed | stored | random 40%: chance / size | "
         "10 providers, 4 down: chance / size | 5 providers, 2 down: chance / size |",
         "|---|---|---|---|---|---|---|---|"]
    for rule, R, k, pl in CASES:
        c = [x for x in res if (x["rule"], x["R"], x["k"], x["place"]) == (rule, R, k, pl)]
        mu = lambda f: float(np.mean([x[f] for x in c]))
        def cell(key):
            n = sum(x["lostn_" + key] for x in c)
            size = sum(x["lostsum_" + key] for x in c) / n if n else 0.0
            return f"{100*mu('risk_'+key):.1f}% / {size:.0f}"
        L.append(f"| {rule} | {R} | {k} | {pl} | {mu('stored'):,.0f} | {cell('random40')} | "
                 f"{cell('p10')} | {cell('p5')} |")
    md = os.path.join(RESULTS_DIR, "pinned_correlated.md")
    open(md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
