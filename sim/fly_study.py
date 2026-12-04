"""
fly_study — the fruit-fly rule: deciding who shrinks first without ids.

On a fly's back, cells choose which become bristles so that no two neighbours
do, with no ids, no leader and no count of their neighbours: each cell signals
with a slowly rising probability, and a cell that hears a neighbour signal
backs off. Afek, Alon, Barad, Hornstein, Barkai and Bar-Joseph, "A biological
solution to a fundamental distributed computing problem", Science 331 (2011),
show this computes a maximal independent set efficiently. Our shrink race has
the same shape: two overlapping shrinks that would together leave a sector
below R are "neighbours", and only one of them may go.

V6 decides who goes next by id (lowest waits, higher ids yield). The fly rule
keeps V6's safety rule unchanged and replaces only that ordering:

  COUNT    unchanged from V6: at the re-check every racing intender counts as
           already gone; vacate only if at least R copies remain.
  RISE     a node whose shrink condition holds announces with probability p,
           starting at P0 and doubling each eligible epoch it holds back.
  HEAR     it does not announce while it can see ANY racer for the same
           sectors, whatever the racer's id.
  COLLIDE  if the count fails, it cancels (no waiting by rank) and its p falls
           back to P0. Two nodes that announce within one lag of each other
           both cancel and retry at random.

Because COUNT is unchanged, the safety argument for V5/V6 carries over: the
rule only changes WHEN a node announces and that a blocked node cancels rather
than waits, and both are always safe moves. What this study measures is what
the ordering is for: does sharding still converge and stay efficient, or do
collisions make it stall the way V5 can?

Same scenarios, seeds and metrics as v6_study.py; V5 and V6 are re-run here
for a like-for-like table. Nothing in polite_shrink.py changes.
"""
from __future__ import annotations
import argparse
import json
import os
from multiprocessing import Pool
import numpy as np
from polite_shrink import V6, VARIANTS, Config, Sim, Variant, make_world, vacate_half
from decoupled_sim import DecoupledSim
from detector_replication import clopper_pearson
from v6_study import SCEN_A, SCEN_B, SCEN_C, SEED_BASE, TICKS

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "results")
CELLS = os.path.join(RESULTS_DIR, "fly_cells.jsonl")
P0 = float(os.environ.get("FLY_P0", "0.125"))
FLY = Variant("Fly (rising chance, no ids)", hysteresis=True, jitter=True,
              polite=True)
RULES = {"V5": VARIANTS[4], "V6": V6, "Fly": FLY}


class FlyMixin:
    """Overrides the two places V6 uses ids. Works on Sim and on MixedSim
    subclasses: both call `_yields` last, after every other shrink condition."""

    def _fly_state(self):
        if not hasattr(self, "_fly_p"):
            self._fly_p = {}
            self._fly_rng = np.random.default_rng(self.cfg.seed + 8008)
        return self._fly_p

    def _yields(self, a, ilist) -> bool:
        p = self._fly_state()
        vs, ve = vacate_half(a.home, a.level, self.cfg.log2s)
        if any(aid2 != a.aid and max(vs, s2) < min(ve, e2)
               for aid2, s2, e2 in ilist):
            return True                       # HEAR: someone is racing; hold off
        pa = p.get(a.aid, P0)
        if self._fly_rng.random() < pa:
            p[a.aid] = P0                     # announce; start quiet next time
            return False
        p[a.aid] = min(1.0, 2 * pa)           # RISE
        return True

    def _execute_intent(self, a):
        cfg = self.cfg
        cov, lvl, _icov, ilist = self._view(a)
        vs, ve = vacate_half(a.home, a.level, cfg.log2s)
        eff = cov[vs:ve].astype(np.int32)
        if int(lvl[a.aid]) >= a.level:
            eff -= 1
        for aid2, s2, e2 in ilist:            # COUNT: every racer is gone
            if aid2 == a.aid:
                continue
            lo, hi = max(vs, s2), min(ve, e2)
            if lo < hi:
                eff[lo - vs:hi - vs] -= 1
        if eff.min() >= cfg.redundancy:
            self._do_shrink(a)
            return
        a.intent_at = -1                      # COLLIDE: cancel, back to quiet
        a.shrink_acc = 0
        self.cancels += 1
        self._fly_state()[a.aid] = P0
        if self._agentinfo_for(a) and a.decl_level >= 0:
            a.decl_level = -1
            self.publishes += 1


class FlySim(FlyMixin, Sim):
    pass


class FlyDecoupledSim(FlyMixin, DecoupledSim):
    pass


def run(args):
    part, scen, rule, seed = args
    cfg = Config(seed=seed)
    kw = {**SCEN_A, **SCEN_B, **SCEN_C}[scen]
    initial, events, joins = make_world(cfg, TICKS, **kw)
    v = RULES[rule]
    fly = rule == "Fly"
    if part == "C":
        cls = FlyDecoupledSim if fly else DecoupledSim
        sim = cls(cfg, [v] * len(initial), events, initial, joins,
                  1.0, death_lag=192)
    else:
        sim = (FlySim if fly else Sim)(cfg, v, events, initial, joins)
    m = sim.run(TICKS)
    held = np.array(m.held_zero)
    lvl = np.array(m.mean_level)
    # Settling time: first tick at which the mean level, falling from full
    # arc, comes within 0.5 of its final value. (A 0.1 band never holds: the
    # mean level jitters by more than that at equilibrium.)
    final = float(lvl[-300:].mean())
    near = np.nonzero(lvl[:1500] <= final + 0.5)[0]
    settle = int(near[0]) if len(near) else 1500
    return {"part": part, "scen": scen, "rule": rule, "seed": seed, "p0": P0,
            "held_loss": int(held.sum()), "any_loss": bool(held.sum() > 0),
            "declared_loss": int(np.array(m.zero_sectors).sum()),
            "exposure": float(np.array(m.frac_under).sum()),
            "eq_level": final, "settle": settle,
            "sync": int(m.cum_sync[-1]),
            "announces": int(sim.announces), "cancels": int(sim.cancels)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds-a", type=int, default=48)
    ap.add_argument("--seeds-b", type=int, default=100)
    ap.add_argument("--seeds-c", type=int, default=72)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    work = []
    for part, scens, n in (("A", SCEN_A, a.seeds_a), ("B", SCEN_B, a.seeds_b),
                           ("C", SCEN_C, a.seeds_c)):
        work += [(part, s, r, SEED_BASE + i) for s in scens for r in RULES
                 for i in range(n)]
    os.makedirs(RESULTS_DIR, exist_ok=True)
    rows, done = [], set()
    if os.path.exists(CELLS):
        for line in open(CELLS, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                if r.get("p0", P0) != P0:
                    continue
                rows.append(r)
                done.add((r["part"], r["scen"], r["rule"], r["seed"]))
    todo = [w for w in work if w not in done]
    print(f"fly study (P0={P0}): {len(work)} runs ({len(todo)} to run)", flush=True)
    with open(CELLS, "a", encoding="utf-8") as fh, Pool(a.procs) as pool:
        for i, r in enumerate(pool.imap_unordered(run, todo), 1):
            fh.write(json.dumps(r) + "\n"); fh.flush(); rows.append(r)
            if i % 50 == 0 or i == len(todo):
                print(f"  {i}/{len(todo)}", flush=True)
    summarise(rows)


def summarise(rows):
    import sys
    L = [f"# The fruit-fly rule against V5 and V6 at N = 200 (P0 = {P0})", "",
         "Fly = V6's count rule, with the id ordering replaced by a rising "
         "announce probability, holding off while any racer is visible, and "
         "cancel-and-retry on collision. Scenarios and seeds as v6_study.py "
         f"({SEED_BASE}+). 'settle' = ticks until the mean arc level comes "
         "within 0.5 of equilibrium (median). 95% intervals are exact.", "",
         f"Environment: Python {sys.version.split()[0]}, numpy {np.__version__}.", ""]

    def block(part, title, scens):
        out = [f"## {title}", "",
               "| scenario | rule | runs losing data | 95% CI | declared loss | "
               "time below R | eq. arc level | settle | sync cost | cancel rate |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        for s in scens:
            for r in RULES:
                c = [x for x in rows if x["part"] == part and x["scen"] == s
                     and x["rule"] == r]
                if not c:
                    continue
                n = len(c); k = sum(x["any_loss"] for x in c)
                lo, hi = clopper_pearson(k, n)
                dl = sum(x["declared_loss"] for x in c)
                lv = float(np.mean([x["eq_level"] for x in c]))
                st = float(np.median([x["settle"] for x in c]))
                sy = float(np.mean([x["sync"] for x in c]))
                an = sum(x["announces"] for x in c); ca = sum(x["cancels"] for x in c)
                cr = ca / an if an else 0.0
                ex = float(np.mean([x["exposure"] for x in c]))
                out.append(f"| {s} | **{r}** | {k}/{n} | {100*lo:.0f}–{100*hi:.0f}% | "
                           f"{dl:,} | {ex:,.0f} | {lv:.2f} | {st:.0f} | {sy:,.0f} | "
                           f"{100*cr:.1f}% |")
        return out + [""]
    L += block("A", "A. Standard scenarios", SCEN_A)
    L += block("B", "B. Storm severity", SCEN_B)
    L += block("C", "C. Stress: storm 50%, death detection 192 ticks late", SCEN_C)
    out = os.path.join(RESULTS_DIR, f"fly_summary_p0_{P0}.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L)); print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
