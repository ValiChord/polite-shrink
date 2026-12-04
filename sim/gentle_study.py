"""
gentle_study — "leave gently", the rule three unrelated fields converged on
in the cross-field scan (Chazan and Miranker 1969, asynchronous iteration;
Mitzenmacher 1998/2001, stale load information makes choosers herd;
Even-Dar and Mansour 2005 / Berenbrink et al. 2006, concurrent selfish
moves converge when each moves with probability proportional to its gain).

Rule: a node that may shrink (every other condition met, including V6's or
V7's own yield) still announces only with probability p = (c - R) / c, where
c is the fewest copies it sees in the half it would drop, itself included.
In expectation as many announce as there are spare copies. Otherwise it holds
off and tries again at its next evaluation. The re-check is untouched, so
this cannot affect safety; it can only change how many race, how fast
storage comes down, and how much is re-fetched.

  gentle      c from the view as it stands
  gentle-ann  c after taking out announced leavers (icov), so nodes already
              on their way out are not counted as spare copies twice

Scenarios and seeds as fly_vs_v7.py; the baselines (V6+alongside, V7 at
R = 5) are read from results/fly_vs_v7.jsonl, same seeds.

Usage: python sim/gentle_study.py [--seeds-a N] [--seeds-b N] [--procs P]
Output: results/gentle_study.md, results/gentle_study.jsonl
"""
from __future__ import annotations
import argparse
import json
import os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, Sim, make_world, vacate_half
from band_sim import V7Mixin
from detector_replication import clopper_pearson
from fly_vs_v7 import Storage, V7ARM, ALONG, STORM_AT, RESULTS_DIR
from v6_study import SCEN_A, SCEN_B, SEED_BASE, TICKS

OUT = os.path.join(RESULTS_DIR, "gentle_study.jsonl")
BASE = os.path.join(RESULTS_DIR, "fly_vs_v7.jsonl")
CASES = [(r, m) for r in ("V6+alongside", "V7") for m in ("gentle", "gentle-ann")]


class GentleMixin:
    def _init_gentle(self, mode):
        self.gmode = mode
        self.grng = np.random.default_rng(self.cfg.seed + 999)
        self.held_back = 0

    def _yields(self, a, ilist):
        if super()._yields(a, ilist):
            return True
        cfg = self.cfg
        vs, ve = vacate_half(a.home, a.level, cfg.log2s)
        cov, lvl, icov, _il = self._view(a)
        c = cov[vs:ve].astype(np.int32)
        if int(lvl[a.aid]) < a.level:      # peers did not yet count me
            c = c + 1
        if self.gmode == "gentle-ann":
            c = c - icov[vs:ve]
        c = int(c.min())
        R = cfg.redundancy
        p = 1.0 if c <= 0 else max(0.0, min(1.0, (c - R) / c))
        if self.grng.random() < p:
            return False
        self.held_back += 1
        return True


class GentleS(Storage, GentleMixin, V7Mixin, Sim):
    def __init__(self, cfg, arm, mode, events, initial, joins):
        Sim.__init__(self, cfg, __import__("polite_shrink").V6, events, initial, joins)
        self._init_v7(arm, 10**6)
        self._init_gentle(mode)


def run(args):
    part, scen, rule, mode, seed = args
    cfg = Config(seed=seed)
    initial, events, joins = make_world(cfg, TICKS, **{**SCEN_A, **SCEN_B}[scen])
    sim = GentleS(cfg, V7ARM if rule == "V7" else ALONG, mode, events, initial, joins)
    m = sim.run(TICKS)
    held = np.array(m.held_zero)
    end = sim._measure()
    stormy = "storm_at" in {**SCEN_A, **SCEN_B}[scen]
    return {"part": part, "scen": scen, "rule": f"{rule} {mode}", "R": 5, "seed": seed,
            **{f"pre_{k}": v for k, v in sim._pre.items()},
            **{f"end_{k}": v for k, v in end.items()},
            "any_loss": bool(held.sum() > 0),
            "loss_at_storm_tick": bool(stormy and held[STORM_AT] > 0),
            "exposure": float(np.array(m.frac_under).sum()),
            "sync": int(m.cum_sync[-1]),
            "announces": int(sim.announces), "cancels": int(sim.cancels),
            "held_back": int(sim.held_back)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds-a", type=int, default=24)
    ap.add_argument("--seeds-b", type=int, default=100)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    work = []
    for part, scens, n in (("A", SCEN_A, a.seeds_a), ("B", SCEN_B, a.seeds_b)):
        work += [(part, s, r, m, SEED_BASE + i) for s in scens for r, m in CASES
                 for i in range(n)]
    rows, done = [], set()
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            if line.strip():
                x = json.loads(line); rows.append(x)
                done.add((x["part"], x["scen"], x["rule"], x["seed"]))
    todo = [w for w in work if (w[0], w[1], f"{w[2]} {w[3]}", w[4]) not in done]
    print(f"{len(work)} runs ({len(todo)} to run)", flush=True)
    with open(OUT, "a", encoding="utf-8") as fh, Pool(a.procs) as pool:
        for i, x in enumerate(pool.imap_unordered(run, todo), 1):
            fh.write(json.dumps(x) + "\n"); fh.flush(); rows.append(x)
            if i % 100 == 0:
                print(f"  {i}/{len(todo)}", flush=True)
    base = [json.loads(l) for l in open(BASE, encoding="utf-8") if l.strip()]
    base = [x for x in base if x["R"] == 5 and x["rule"] in ("V6+alongside", "V7")
            and x["seed"] < SEED_BASE + (a.seeds_a if x["part"] == "A" else a.seeds_b)]
    allrows = base + rows
    names = ["V6+alongside", "V6+alongside gentle", "V6+alongside gentle-ann",
             "V7", "V7 gentle", "V7 gentle-ann"]
    L = ["# Leave gently", "",
         f"N = 200, R = 5, {TICKS} ticks, seeds from {SEED_BASE}. gentle: a node "
         "that may shrink announces with probability (c - R)/c; gentle-ann: c "
         "excludes announced leavers. Baselines from fly_vs_v7.jsonl (same seeds). "
         "'cancels' = announced shrinks abandoned at re-check (racing wasted).", "",
         "| scenario | rule | runs losing data | 95% CI | stored before storm | "
         "stored at end | time below R | re-fetch | announces | cancels |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for s in list(SCEN_A) + list(SCEN_B):
        for r in names:
            c = [x for x in allrows if x["scen"] == s and x["rule"] == r]
            if not c:
                continue
            k = sum(x["any_loss"] for x in c); lo, hi = clopper_pearson(k, len(c))
            mu = lambda f: float(np.mean([x[f] for x in c]))
            L.append(f"| {s} | {r} | {k}/{len(c)} | {100*lo:.0f}-{100*hi:.0f}% | "
                     f"{mu('pre_stored'):,.0f} | {mu('end_stored'):,.0f} | "
                     f"{mu('exposure'):,.0f} | {mu('sync'):,.0f} | "
                     f"{mu('announces'):,.0f} | {mu('cancels'):,.0f} |")
        L.append("|  |  |  |  |  |  |  |  |  |  |")
    md = os.path.join(RESULTS_DIR, "gentle_study.md")
    open(md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
