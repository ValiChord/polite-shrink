"""
fly_equal_storage — is the fly rule's storm-40 loss the ordering, or just
running leaner?

In fly_study the fly rule settled at a lower arc level than V6 (0.92 against
1.10 at storm40), so it held fewer copies when the storm hit. Fewer copies at
the storm tick means more sectors whose every holder dies at once, whatever
the rule. This puts both rules on one curve of loss against storage by
varying R: V6 at R = 4 and 5, Fly at R = 5 and 6. If Fly at matching storage
loses no more often than V6, the loss was leanness, not the ordering.
(Precedent: v7_equal_storage.py.)

Storage is measured just before the storm (t = 1499): total sectors held by
live nodes, and mean copies per sector.

Usage: python sim/fly_equal_storage.py [--seeds N] [--procs P]
Output: results/fly_equal_storage.md, results/fly_equal_storage.jsonl
"""
from __future__ import annotations
import argparse
import json
import os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import V6, Config, Sim, block, make_world
from detector_replication import clopper_pearson
from fly_study import FLY, P0, FlySim, RESULTS_DIR
from v6_study import SCEN_B, SEED_BASE, TICKS

STORM_AT = 1500
CASES = [("V6", 4), ("V6", 5), ("Fly", 5), ("Fly", 6)]
OUT = os.path.join(RESULTS_DIR, "fly_equal_storage.jsonl")


class StoreMixin:
    def step(self):
        if self.t == STORM_AT - 1:
            live = [a for a in self.agents if a.alive]
            cov = np.zeros(self.cfg.sectors, dtype=np.int32)
            for a in live:
                s, e = block(a.home, a.level, self.cfg.log2s)
                cov[s:e] += 1
            self._pre = {"stored": int(sum(e - s for s, e in
                                           (block(a.home, a.level, self.cfg.log2s)
                                            for a in live))),
                         "copies": float(cov.mean()), "min_copies": int(cov.min())}
        super().step()


class V6S(StoreMixin, Sim):
    pass


class FlyS(StoreMixin, FlySim):
    pass


def run(args):
    scen, rule, R, seed = args
    cfg = replace(Config(seed=seed), redundancy=R)
    initial, events, joins = make_world(cfg, TICKS, **SCEN_B[scen])
    sim = (V6S(cfg, V6, events, initial, joins) if rule == "V6"
           else FlyS(cfg, FLY, events, initial, joins))
    m = sim.run(TICKS)
    held = np.array(m.held_zero)
    return {"scen": scen, "rule": rule, "R": R, "seed": seed, "p0": P0,
            **sim._pre, "any_loss": bool(held.sum() > 0),
            "loss_at_storm_tick": bool(held[STORM_AT] > 0),
            "declared_loss": int(np.array(m.zero_sectors).sum()),
            "exposure": float(np.array(m.frac_under).sum()),
            "sync": int(m.cum_sync[-1])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=100)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    work = [(s, r, R, SEED_BASE + i) for s in SCEN_B for r, R in CASES
            for i in range(a.seeds)]
    rows, done = [], set()
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            if line.strip():
                r = json.loads(line); rows.append(r)
                done.add((r["scen"], r["rule"], r["R"], r["seed"]))
    todo = [w for w in work if w not in done]
    print(f"{len(work)} runs ({len(todo)} to run)", flush=True)
    with open(OUT, "a", encoding="utf-8") as fh, Pool(a.procs) as pool:
        for i, r in enumerate(pool.imap_unordered(run, todo), 1):
            fh.write(json.dumps(r) + "\n"); fh.flush(); rows.append(r)
            if i % 50 == 0:
                print(f"  {i}/{len(todo)}", flush=True)
    L = ["# Fly against V6 at comparable storage", "",
         f"{a.seeds} seeds per cell (from {SEED_BASE}), N = 200, storm at "
         f"t = {STORM_AT}, Fly P0 = {P0}. Storage is measured at t = "
         f"{STORM_AT - 1}, just before the storm. 'lost at storm tick' = runs "
         "whose loss began on the storm tick itself (every holder died at "
         "once), which no ordering rule can prevent.", "",
         "| scenario | rule | R | stored before storm | mean copies | "
         "runs losing data | 95% CI | lost at storm tick | time below R | sync |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for s in SCEN_B:
        for r, R in CASES:
            c = [x for x in rows if x["scen"] == s and x["rule"] == r and x["R"] == R]
            if not c:
                continue
            k = sum(x["any_loss"] for x in c); lo, hi = clopper_pearson(k, len(c))
            L.append(f"| {s} | **{r}** | {R} | {np.mean([x['stored'] for x in c]):,.0f} | "
                     f"{np.mean([x['copies'] for x in c]):.1f} | {k}/{len(c)} | "
                     f"{100*lo:.0f}–{100*hi:.0f}% | "
                     f"{sum(x['loss_at_storm_tick'] for x in c)} | "
                     f"{np.mean([x['exposure'] for x in c]):,.0f} | "
                     f"{np.mean([x['sync'] for x in c]):,.0f} |")
    md = os.path.join(RESULTS_DIR, "fly_equal_storage.md")
    with open(md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
