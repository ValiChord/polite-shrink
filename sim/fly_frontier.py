"""
fly_frontier — safety per unit of storage, and why layouts differ.

Step 1 (the frontier): each rule at several R. For every run the layout just
before the storm (t = 1499) is hit with random die-offs of 30%, 40% and 50%
of live nodes (KILLS draws each), giving the chance that a die-off of that
size loses data. Stored sectors and re-fetching (before and after the storm)
are recorded, and the run carries on through the scripted 40% storm.

Step 2 (the copysets test): a sector is lost only if EVERY node holding it
dies. Sectors with the same holders form one "holder group"; a die-off loses
data iff it wipes out a whole group. Cidon et al., "Copysets: Reducing the
Frequency of Data Loss in Cloud Storage", USENIX ATC 2013, show that the
number of distinct groups, not just the copy count, sets how often a mass
failure loses data. For each layout we count the distinct groups by size and
compute the copysets prediction

    predicted loss chance = 1 - prod over groups g of (1 - q(|g|)),
    q(c) = C(n - c, k - c) / C(n, k)  (chance a random k-of-n kill takes all c)

which treats groups as independent. If this prediction tracks the measured
chance across rules, layout differences are explained by group counts.

Usage: python sim/fly_frontier.py [--seeds N] [--procs P]
Output: results/fly_frontier.md, results/fly_frontier.jsonl
"""
from __future__ import annotations
import argparse
import json
import os
from dataclasses import replace
from math import comb
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, block, make_world
from fly_vs_v7 import build, STORM_AT, RESULTS_DIR
from v6_study import SCEN_B, SEED_BASE, TICKS

KILLS = 2000
FRACS = (0.3, 0.4, 0.5)
CASES = ([("V6", 5)] + [("V6+alongside", r) for r in (4, 5, 6)]
         + [("Fly", r) for r in (5, 6, 7)] + [("V7", r) for r in (5, 6, 7, 8)]
         + [("Fly+V7 growth", r) for r in (5, 6, 7)])
OUT = os.path.join(RESULTS_DIR, "fly_frontier.jsonl")


def layout(sim):
    cfg = sim.cfg
    live = [a for a in sim.agents if a.alive]
    M = np.zeros((len(live), cfg.sectors), bool)
    for i, a in enumerate(live):
        s, e = block(a.home, a.level, cfg.log2s)
        M[i, s:e] = True
    return M


def analyse(M, seed):
    n = M.shape[0]
    cols = {}
    for j in range(M.shape[1]):
        key = M[:, j].tobytes()
        cols.setdefault(key, np.nonzero(M[:, j])[0])
    groups = list(cols.values())
    # Minimal groups: a holder set that contains another holder set can only
    # be wiped out if the smaller one is too, so it adds no risk of its own.
    bits = [sum(1 << int(i) for i in g) for g in groups]
    order = sorted(range(len(groups)), key=lambda i: len(groups[i]))
    keep = []
    for i in order:
        if not any(bits[j] & bits[i] == bits[j] for j in keep):
            keep.append(i)
    groups = [groups[i] for i in keep]
    sizes = np.array([len(g) for g in groups])
    out = {"n_live": n, "stored": int(M.sum()), "copies": float(M.sum(0).mean()),
           "min_copies": int(M.sum(0).min()), "groups": len(groups),
           "all_groups": len(cols)}
    for c in range(int(sizes.min()), int(sizes.min()) + 3):
        out[f"groups_min+{c - int(sizes.min())}"] = int((sizes == c).sum())
    rng = np.random.default_rng(seed + 77)
    for f in FRACS:
        k = int(f * n)
        pred = 1.0
        for c in sizes:
            pred *= 1 - (comb(n - c, k - c) / comb(n, k) if c <= k else 0.0)
        dead = np.zeros((KILLS, n), bool)
        for i in range(KILLS):
            dead[i, rng.choice(n, k, replace=False)] = True
        lost = np.zeros(KILLS, bool)
        for g in groups:
            lost |= dead[:, g].all(1)
        out[f"risk_{int(f*100)}"] = float(lost.mean())
        out[f"pred_{int(f*100)}"] = 1 - pred
    return out


def run(args):
    rule, R, seed = args
    cfg = replace(Config(seed=seed), redundancy=R)
    initial, events, joins = make_world(cfg, TICKS, **SCEN_B["storm40"])
    sim = build(rule, cfg, events, initial, joins)
    sim.run(STORM_AT - 1)
    M = layout(sim)
    sync_pre = int(sim.m.cum_sync[-1])
    sim.run(TICKS - (STORM_AT - 1))
    held = np.array(sim.m.held_zero)
    return {"rule": rule, "R": R, "seed": seed, **analyse(M, seed),
            "sync_pre": sync_pre, "sync_post": int(sim.m.cum_sync[-1]) - sync_pre,
            "storm40_loss": bool(held.sum() > 0)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=60)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    work = [(r, R, SEED_BASE + i) for r, R in CASES for i in range(a.seeds)]
    rows, done = [], set()
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            if line.strip():
                r = json.loads(line); rows.append(r)
                done.add((r["rule"], r["R"], r["seed"]))
    todo = [w for w in work if w not in done]
    print(f"{len(work)} runs ({len(todo)} to run)", flush=True)
    with open(OUT, "a", encoding="utf-8") as fh, Pool(a.procs) as pool:
        for i, r in enumerate(pool.imap_unordered(run, todo), 1):
            fh.write(json.dumps(r) + "\n"); fh.flush(); rows.append(r)
            if i % 100 == 0:
                print(f"  {i}/{len(todo)}", flush=True)
    summarise(rows, a.seeds)


def summarise(rows, seeds):
    L = ["# Safety per unit of storage, and holder groups", "",
         f"{seeds} seeds (from {SEED_BASE}), N = 200, storm40 world. Layout taken "
         f"at t = {STORM_AT - 1}; each hit with {KILLS} random die-offs per size. "
         "'risk' = measured chance a die-off of that size loses data; 'pred' = "
         "copysets prediction from the holder groups alone. 'groups' = minimal "
         "holder sets (no superset of another); 'thinnest groups' = groups at the minimum copy count. "
         "Re-fetch before = sync up to t = 1499; after = sync from the storm on.", "",
         "| rule | R | stored | copies | groups | thinnest groups | risk 30% | "
         "risk 40% | pred 40% | risk 50% | re-fetch before | re-fetch after | "
         "storm40 runs lost |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r, R in CASES:
        c = [x for x in rows if x["rule"] == r and x["R"] == R]
        if not c:
            continue
        mu = lambda f: float(np.mean([x[f] for x in c]))
        L.append(f"| **{r}** | {R} | {mu('stored'):,.0f} | {mu('copies'):.1f} | "
                 f"{mu('groups'):.0f} | {mu('groups_min+0'):.1f} | "
                 f"{100*mu('risk_30'):.1f}% | {100*mu('risk_40'):.1f}% | "
                 f"{100*mu('pred_40'):.1f}% | {100*mu('risk_50'):.1f}% | "
                 f"{mu('sync_pre'):,.0f} | {mu('sync_post'):,.0f} | "
                 f"{sum(x['storm40_loss'] for x in c)}/{len(c)} |")
    md = os.path.join(RESULTS_DIR, "fly_frontier.md")
    with open(md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
