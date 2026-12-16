"""
jitter — does a random shrink wait blunt the league's attacks? (December 2026)

Idea (from arXiv 2612.15100, by analogy only): a structure whose next move is
predictable can be beaten by an attacker who watches it; randomness the
attacker cannot see is the defence. Our rules wait a FIXED 50 ticks between
announcing a shrink and doing it. Phase 1's data losses came from hiding
deaths for longer than that wait.

Variants of the shrink wait (applied to all three rules alike; the shortest
wait never drops below 50, because V6's safety argument needs > 2 x lag_max):

  fixed 50       today's rule
  fixed 75       longer, predictable
  random 50-100  same mean as fixed 75, unpredictable
  fixed 100      longer still
  random 50-150  same mean as fixed 100, unpredictable

The fair test of "randomness" is random vs fixed at the SAME mean wait; a
longer wait is a separate defence, paid for in slower shrinking (storage).

Attacks:
  1. every attack the league archived (phase 1 open-loop bests, phase 2
     reactive bests, and phase 1's PCT baselines that lost data), replayed on
     the 8 held-out worlds;
  2. a fresh batch of PCT-style attacks (the baseline that found phase 1's
     losses), on the 4 search worlds.
Attacks are not re-evolved against each variant; that is a later step if
randomness looks useful.

Usage: python sim/jitter.py [--procs 2] [--npct 120] [--smoke]
Output: results/jitter/*.jsonl, results/jitter.md
"""
from __future__ import annotations
import argparse, ast, copy, json, os, random, time
from multiprocessing import Pool
from dataclasses import replace
import numpy as np
import league as L1
import league2 as L2
from polite_shrink import Config, make_world
from fly_vs_v7 import ALONG, V7ARM, RESULTS_DIR

VARIANTS = {"fixed 50": (50, 0), "fixed 75": (75, 0), "random 50-100": (50, 50),
            "fixed 100": (100, 0), "random 50-150": (50, 100)}
OUT = os.path.join(RESULTS_DIR, "jitter")


class JitterMixin:
    """After each tick, any shrink announced this tick gets its wait drawn
    uniformly from [lo, lo + spread] (the base rule sets exactly lo)."""
    wait_lo, wait_spread, rng_wait = 50, 0, None

    def step(self):
        t0 = self.t
        prev = [a.intent_at for a in self.agents]
        super().step()
        if self.wait_spread:
            for i, a in enumerate(self.agents[:len(prev)]):
                if a.alive and a.intent_at == t0 + self.wait_lo and prev[i] != a.intent_at:
                    a.intent_at += int(self.rng_wait.integers(0, self.wait_spread + 1))


class JLeague(JitterMixin, L1.LeagueSim):
    pass


class JReactive(JitterMixin, L2.ReactiveSim):
    pass


_SNAPS = {}


def build(variant, rule, seed, n):
    kind, r = L1.RULES[rule]
    lo, spread = VARIANTS[variant]
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2, redundancy=r,
                  intent_delay=lo)
    ini, ev, jo = make_world(cfg, L1.TEND)
    sim = JLeague(cfg, V7ARM if kind == "v7" else ALONG, ev, ini, jo, mode=None)
    sim.late, sim.loss, sim.real = 0, 0.0, kind == "real"
    sim.wait_lo, sim.wait_spread = lo, spread
    sim.rng_wait = np.random.default_rng(seed + 31)
    for _ in range(L1.T0):
        sim.step()
    return sim


def evaluate(args):
    genome, variant, rule, seed = args
    key = (variant, rule, seed)
    if key not in _SNAPS:
        _SNAPS[key] = build(variant, rule, seed, L1.N)
    sim = copy.deepcopy(_SNAPS[key])
    if "policy" in genome:
        sim.__class__ = JReactive
    sim.arm_attack(genome)
    stored0 = int(sim.held().sum())
    sync0 = sim.sync_cost
    ever0 = np.zeros(sim.cfg.sectors, dtype=bool)
    min_held, below, peak = 99, 0, stored0
    for _ in range(L1.TEND - L1.T0):
        sim.step()
        h = sim.held()
        ever0 |= h == 0
        min_held = min(min_held, int(h.min()))
        below += int((h < L1.FLOOR).sum())
        peak = max(peak, int(h.sum()))
    return dict(variant=variant, rule=rule, seed=seed, lost=int(ever0.sum()),
                min_held=min_held, below5=below, stored0=stored0, peak=peak,
                copied=sim.sync_cost - sync0)


def _parse(v):
    return ast.literal_eval(v) if isinstance(v, str) else v


def archived_attacks():
    """Best attack of every phase 1 and phase 2 exploiter, plus phase 1 PCT
    baselines that lost data on any world."""
    out = []
    for phase, d in (("phase 1", "league"), ("phase 2", "league2")):
        folder = os.path.join(RESULTS_DIR, d)
        for f in sorted(os.listdir(folder)):
            if f.startswith("evolve_") and f.endswith(".jsonl"):
                rows = [json.loads(x) for x in open(os.path.join(folder, f), encoding="utf-8")]
                rows = [r for r in rows if "genome" in r]
                if rows:
                    out.append((f"{phase} {rows[-1]['name']}", _parse(rows[-1]["genome"])))
    for i, x in enumerate(open(os.path.join(RESULTS_DIR, "league", "baselines.jsonl"),
                               encoding="utf-8")):
        r = json.loads(x)
        res = _parse(r["res"])
        if any(m["lost"] for ms in res.values() for m in ms):
            out.append((f"phase 1 {r['base']} baseline #{i} (lost data)", _parse(r["genome"])))
    return out


def run(pool, label, attacks, seeds, log):
    path = os.path.join(OUT, f"{label}.jsonl")
    if os.path.exists(path):
        log(f"{label}: reused")
        return [json.loads(x) for x in open(path, encoding="utf-8")]
    jobs = [(g, v, r, s) for _name, g in attacks for v in VARIANTS
            for r in L1.RULES for s in seeds]
    t = time.time()
    res = pool.map(evaluate, jobs, chunksize=4)
    rows = []
    for (g, v, r, s), m in zip(jobs, res):
        name = next(nm for nm, gg in attacks if gg is g)
        rows.append(dict(attack=name, **m))
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    log(f"{label}: {len(jobs)} runs in {time.time() - t:.0f}s")
    return rows


def report(rows_arch, rows_pct, n_pct):
    L = ["# Random shrink wait against the league's attacks", "",
         "Generated by `sim/jitter.py`. Every variant changes only the shrink "
         "wait, for all three rules alike. 'Random a-b' draws each wait "
         "uniformly from a to b ticks. Fair comparisons for randomness: "
         "fixed 75 vs random 50-100, and fixed 100 vs random 50-150 "
         "(same mean wait). Judge randomness by the WORST case, not the mean: "
         "by Yao's principle a random rule cannot beat the best fixed rule on "
         "average over a fixed mix of attacks, only against an attacker who "
         "adapts to it (arXiv 2612.15100, section 1.2).", ""]
    for title, rows, note in (
            ("Archived attacks, 8 held-out worlds", rows_arch,
             "best attack of every phase 1 and phase 2 exploiter, plus phase 1 "
             "PCT baselines that lost data"),
            (f"Fresh PCT-style attacks ({n_pct}), 4 search worlds", rows_pct, "")):
        L += [f"## {title}", ""] + ([note, ""] if note else [])
        L += ["| rule | wait | runs losing data | sectors lost (total) | worst run | "
              "fewest copies | sector-ticks below 5 (mean) | stored at attack (mean) | "
              "copied (mean) |", "|---|---|---|---|---|---|---|---|---|"]
        for rule in L1.RULES:
            for v in VARIANTS:
                ms = [m for m in rows if m["rule"] == rule and m["variant"] == v]
                if not ms:
                    continue
                L.append(f"| {rule} | {v} | {sum(1 for m in ms if m['lost'])} of {len(ms)} | "
                         f"{sum(m['lost'] for m in ms)} | {max(m['lost'] for m in ms)} | "
                         f"{min(m['min_held'] for m in ms)} | "
                         f"{np.mean([m['below5'] for m in ms]):,.0f} | "
                         f"{np.mean([m['stored0'] for m in ms]):,.0f} | "
                         f"{np.mean([m['copied'] for m in ms]):,.0f} |")
        L.append("")
    L += ["## Archived attacks that lost data, by variant", "",
          "| attack | rule | " + " | ".join(VARIANTS) + " |",
          "|---|---|" + "---|" * len(VARIANTS)]
    names = sorted({m["attack"] for m in rows_arch})
    for nm in names:
        for rule in L1.RULES:
            cells = []
            for v in VARIANTS:
                ms = [m for m in rows_arch if m["attack"] == nm and m["rule"] == rule
                      and m["variant"] == v]
                cells.append(f"{sum(1 for m in ms if m['lost'])}/{len(ms)}")
            if any(not c.startswith("0/") for c in cells):
                L.append(f"| {nm} | {rule} | " + " | ".join(cells) + " |")
    L.append("")
    open(os.path.join(RESULTS_DIR, "jitter.md"), "w", encoding="utf-8").write("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--npct", type=int, default=120)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    global OUT
    if a.smoke:
        OUT = os.path.join(RESULTS_DIR, "jitter_smoke")
    os.makedirs(OUT, exist_ok=True)
    L1.N = a.n
    logf = open(os.path.join(OUT, "log.txt"), "a", encoding="utf-8")

    def log(s):
        line = time.strftime("%H:%M:%S ") + s
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    arch = archived_attacks()
    rng = random.Random(20261215)
    npct = 2 if a.smoke else a.npct
    pct = [(f"pct #{i}", L1.pct_genome(rng, a.n)) for i in range(npct)]
    held = L1.HELDOUT_SEEDS[:1] if a.smoke else L1.HELDOUT_SEEDS
    search = L1.SEARCH_SEEDS[:1] if a.smoke else L1.SEARCH_SEEDS
    if a.smoke:
        arch = arch[:2]
    log(f"{len(arch)} archived attacks, {len(pct)} PCT attacks, {len(VARIANTS)} waits")
    with Pool(a.procs, initializer=_init, initargs=(a.n,)) as pool:
        ra = run(pool, "archived", arch, held, log)
        rp = run(pool, "pct", pct, search, log)
    report(ra, rp, npct)
    log("done")


def _init(n):
    L1.N = n


if __name__ == "__main__":
    main()
