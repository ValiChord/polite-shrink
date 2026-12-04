"""
fly_vs_v7 — the fly rule against V7, the other rule built to cut V6's
over-storage.

V7 (band_sim.py, REPORT_v7.md) keeps V6's leaving rule and coordinates
GROWING: announce a grow, wait, re-check counting lower-id announced growers
as already there. The fly rule keeps V6's count and replaces the ordering for
LEAVING. The two touch different halves of the controller, so they can also be
combined: "Fly+V7 growth" is the fly leaving rule with V7's coordinated
growth.

Arms (R = target copies):
  V6            today's rule, uncoordinated growth
  V6+alongside  the kitsune2 feat/sharding-v6 default (coordinated growth off)
  V7            V6+alongside, coordinated growth, critical repair (as
                REPORT_v7 runs it: v7_equal_storage.py "V7+critical")
  Fly           fly_study.py's rule
  Fly+V7 growth Fly leaving, V7 coordinated growth with critical repair

Scenarios and seeds as v6_study.py, parts A and B. Part C (late death
detection) is left out: it runs on DecoupledSim, which V7 was never wired to.
Storage is measured just before the storm (t = 1499) and at the end.

Usage: python sim/fly_vs_v7.py [--seeds-a N] [--seeds-b N] [--procs P]
Output: results/fly_vs_v7.md, results/fly_vs_v7.jsonl
"""
from __future__ import annotations
import argparse
import json
import os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import V6, Config, Sim, block, make_world
from band_sim import Arm, V7Mixin
from detector_replication import clopper_pearson
from fly_study import FLY, P0, FlyMixin, RESULTS_DIR
from v6_study import SCEN_A, SCEN_B, SEED_BASE, TICKS

STORM_AT = 1500
OUT = os.path.join(RESULTS_DIR, "fly_vs_v7.jsonl")
V6ARM = Arm("V6")
ALONG = Arm("V6+alongside", alongside=True)
V7ARM = Arm("V7 soft+critical", ceiling="soft", alongside=True, critical=True)
FLYGROW = Arm("Fly+V7 growth", ceiling="soft", critical=True)  # alongside off:
#                                    _yields falls through to the fly rule
CASES = [("V6", 5), ("V6+alongside", 5), ("V7", 5), ("V7", 6),
         ("Fly", 5), ("Fly", 6), ("Fly+V7 growth", 5)]


class Storage:
    def _measure(self):
        live = [a for a in self.agents if a.alive]
        cov = np.zeros(self.cfg.sectors, dtype=np.int32)
        for a in live:
            s, e = block(a.home, a.level, self.cfg.log2s)
            cov[s:e] += 1
        return {"stored": int(cov.sum()), "copies": float(cov.mean()),
                "min_copies": int(cov.min())}

    def step(self):
        if self.t == STORM_AT - 1:
            self._pre = self._measure()
        super().step()


class V7S(Storage, V7Mixin, Sim):
    def __init__(self, cfg, arm, events, initial, joins, variant=V6):
        Sim.__init__(self, cfg, variant, events, initial, joins)
        self._init_v7(arm, 10**6)


class FlyS(Storage, FlyMixin, Sim):
    pass


class FlyV7S(Storage, V7Mixin, FlyMixin, Sim):
    def __init__(self, cfg, arm, events, initial, joins):
        Sim.__init__(self, cfg, FLY, events, initial, joins)
        self._init_v7(arm, 10**6)


def build(rule, cfg, ev, init, jo):
    if rule == "V6":
        return V7S(cfg, V6ARM, ev, init, jo)
    if rule == "V6+alongside":
        return V7S(cfg, ALONG, ev, init, jo)
    if rule == "V7":
        return V7S(cfg, V7ARM, ev, init, jo)
    if rule == "Fly":
        return FlyS(cfg, FLY, ev, init, jo)
    return FlyV7S(cfg, FLYGROW, ev, init, jo)


def run(args):
    part, scen, rule, R, seed = args
    cfg = replace(Config(seed=seed), redundancy=R)
    initial, events, joins = make_world(cfg, TICKS, **{**SCEN_A, **SCEN_B}[scen])
    sim = build(rule, cfg, events, initial, joins)
    m = sim.run(TICKS)
    held = np.array(m.held_zero)
    end = sim._measure()
    stormy = "storm_at" in {**SCEN_A, **SCEN_B}[scen]
    return {"part": part, "scen": scen, "rule": rule, "R": R, "seed": seed,
            "p0": P0, **{f"pre_{k}": v for k, v in sim._pre.items()},
            **{f"end_{k}": v for k, v in end.items()},
            "any_loss": bool(held.sum() > 0),
            "loss_at_storm_tick": bool(stormy and held[STORM_AT] > 0),
            "exposure": float(np.array(m.frac_under).sum()),
            "sync": int(m.cum_sync[-1]),
            "announces": int(sim.announces), "cancels": int(sim.cancels)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds-a", type=int, default=24)
    ap.add_argument("--seeds-b", type=int, default=100)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    work = []
    for part, scens, n in (("A", SCEN_A, a.seeds_a), ("B", SCEN_B, a.seeds_b)):
        work += [(part, s, r, R, SEED_BASE + i) for s in scens for r, R in CASES
                 for i in range(n)]
    rows, done = [], set()
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            if line.strip():
                r = json.loads(line); rows.append(r)
                done.add((r["part"], r["scen"], r["rule"], r["R"], r["seed"]))
    todo = [w for w in work if w not in done]
    print(f"{len(work)} runs ({len(todo)} to run)", flush=True)
    with open(OUT, "a", encoding="utf-8") as fh, Pool(a.procs) as pool:
        for i, r in enumerate(pool.imap_unordered(run, todo), 1):
            fh.write(json.dumps(r) + "\n"); fh.flush(); rows.append(r)
            if i % 100 == 0:
                print(f"  {i}/{len(todo)}", flush=True)
    summarise(rows)


def summarise(rows):
    L = ["# The fly rule against V7", "",
         f"N = 200, {TICKS} ticks, seeds from {SEED_BASE}; Fly P0 = {P0}. "
         "'stored' = sectors held by live nodes (t = 1499 for 'before storm', "
         "else at the end); 'copies' = mean copies per sector. 'at storm tick' "
         "= losing runs whose loss is already there on the storm tick (every "
         "holder died at once). 95% intervals are exact.", "",
         "| scenario | rule | R | runs losing data | 95% CI | at storm tick | "
         "stored before storm | stored at end | copies at end | thinnest at end | "
         "time below R | sync |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in list(SCEN_A) + list(SCEN_B):
        for r, R in CASES:
            c = [x for x in rows if x["scen"] == s and x["rule"] == r and x["R"] == R]
            if not c:
                continue
            k = sum(x["any_loss"] for x in c); lo, hi = clopper_pearson(k, len(c))
            mu = lambda f: float(np.mean([x[f] for x in c]))
            L.append(f"| {s} | **{r}** | {R} | {k}/{len(c)} | {100*lo:.0f}–{100*hi:.0f}% | "
                     f"{sum(x['loss_at_storm_tick'] for x in c)} | "
                     f"{mu('pre_stored'):,.0f} | {mu('end_stored'):,.0f} | "
                     f"{mu('end_copies'):.1f} | {mu('end_min_copies'):.1f} | "
                     f"{mu('exposure'):,.0f} | {mu('sync'):,.0f} |")
        L.append("|  |  |  |  |  |  |  |  |  |  |  |  |")
    md = os.path.join(RESULTS_DIR, "fly_vs_v7.md")
    with open(md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
