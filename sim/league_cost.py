"""
league_cost — step 1 of docs/EXPLOITER_LEAGUE.md: how long does one
adversary evaluation take on TriSim, and does a warmed snapshot help?

For each rule and network size: run a world to the event time t0 (the
"warm-up"), copy the simulator (the "snapshot"), then run the 1,500 ticks
after the event from the copy (the "evaluation"). The 30%-kill scenario with
deaths seen 24 ticks late (late24) is used, as in three_rules.py.

Usage: python sim/league_cost.py [--sizes 200,100] [--reps 3]
Prints one line per rule and size; writes results/league_cost.md.
"""
from __future__ import annotations
import argparse, copy, sys, time, types

# The simulator imports matplotlib only to draw charts; timing needs none.
# Stand in a do-nothing module when it is not installed.
try:
    import matplotlib  # noqa: F401
except ImportError:
    class _Any:
        def __getattr__(self, name):
            return _Any()

        def __call__(self, *a, **k):
            return _Any()

        def __getitem__(self, k):
            return _Any()

        def __setitem__(self, k, v):
            pass

    class _Dummy(types.ModuleType):
        def __getattr__(self, name):
            return _Any()
    for _m in ("matplotlib", "matplotlib.pyplot"):
        sys.modules[_m] = _Dummy(_m)
from dataclasses import replace
from polite_shrink import Config, make_world
from fly_vs_v7 import ALONG, V7ARM, RESULTS_DIR
import three_rules as tr

RULES = {"V6+V4 R5": ("v6", 5), "V7+V4 R7": ("v7", 7), "V6r+V4 R7": ("real", 7)}


def build(n, kind, r, seed):
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2, redundancy=r)
    ini, ev, jo = make_world(cfg, tr.TICKS, storm_at=tr.T0, storm_frac=0.30)
    sim = tr.TriSim(cfg, V7ARM if kind == "v7" else ALONG, ev, ini, jo, mode=None)
    sim.late, sim.loss, sim.real = 24, 0.0, kind == "real"
    return sim


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", default="200,100")
    ap.add_argument("--reps", type=int, default=3)
    a = ap.parse_args()
    rows = []
    for n in [int(x) for x in a.sizes.split(",")]:
        for rule, (kind, r) in RULES.items():
            sim = build(n, kind, r, tr.SEED_BASE)
            t = time.perf_counter()
            for _ in range(tr.T0):
                sim.step()
            warm = time.perf_counter() - t
            t = time.perf_counter()
            snap = copy.deepcopy(sim)
            copy_s = time.perf_counter() - t
            evals = []
            for _ in range(a.reps):
                s = copy.deepcopy(snap)
                t = time.perf_counter()
                for _ in range(tr.TICKS - tr.T0):
                    s.step()
                evals.append(time.perf_counter() - t)
            ev = sorted(evals)[len(evals) // 2]
            row = dict(n=n, rule=rule, warm=warm, copy=copy_s, eval=ev)
            rows.append(row)
            print(f"N={n} {rule}: warm-up {warm:.1f}s, copy {copy_s:.2f}s, "
                  f"evaluation {ev:.1f}s (median of {a.reps})", flush=True)
    lines = ["# Exploiter league, step 1: cost of one evaluation", "",
             "TriSim, late24 scenario (30% killed at t = 2500, deaths seen 24 "
             "ticks late), one seed. Warm-up = ticks 0-2500; evaluation = the "
             "1,500 ticks after the event, run from a copy of the warmed "
             "simulator. One process on the study PC.", "",
             "| N | rule | warm-up (s) | copy (s) | evaluation (s) |",
             "|---|---|---|---|---|"]
    lines += [f"| {r['n']} | {r['rule']} | {r['warm']:.1f} | {r['copy']:.2f} | "
              f"{r['eval']:.1f} |" for r in rows]
    open(f"{RESULTS_DIR}/league_cost.md", "w", encoding="utf-8").write(
        "\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
