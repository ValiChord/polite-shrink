"""
per_range — what protects data in a sudden die-off: total storage, how
data is shared between NODES, or how copies are spread across RANGES?
(December 2026)

handover.py and pileup_cures.py found that every loss starts at the kill
tick, that loss mostly follows storage, and that the size tax (which keeps
some near-full-arc nodes) loses less than its storage predicts. Each run
there gave one yes/no answer. Here each world is run to just before the
kill (t = STORM_AT - 1), and its layout is scored exactly:

  p_loss     chance that killing a random 40% of live nodes leaves some
             sector with no holder (Monte Carlo, DRAWS draws, holders as
             they actually overlap)
  exp_lost   expected sectors lost (sum over sectors of the chance that all
             its holders are among the killed; hypergeometric, exact)
  stored     sector copies held; top10: busiest 10% of nodes' share
  at5, le6, le7, min_copies: how many sectors sit at 5 or fewer, 6 or fewer,
             7 or fewer copies, and the lowest count

Arms: V6+V4 R5, real-only R5-7, V7+V4 R5-7, size tax R5-6, lease R5-6,
same worlds (seeds) as handover.py.

Usage: python sim/per_range.py [--seeds N] [--procs P]
Output: results/per_range.md, results/per_range.jsonl
"""
from __future__ import annotations
import argparse, json, os
from dataclasses import replace
from math import comb
from multiprocessing import Pool
import numpy as np
from scipy.stats import spearmanr
from polite_shrink import Config, make_world, block
from fly_vs_v7 import ALONG, V7ARM, RESULTS_DIR
from repair_v7 import top_share
from v6_study import SEED_BASE
from obstacle_doors import STORM_AT, TICKS
from handover import HandoverSim
from pileup_cures import CureSim

N, FRAC, DRAWS = 200, 0.40, 4000
ARMS = {
    "V6+V4 R5": ("v6", None, 5),
    "real-only R5": ("v6", "real", 5), "real-only R6": ("v6", "real", 6),
    "real-only R7": ("v6", "real", 7),
    "V7+V4 R5": ("v7", None, 5), "V7+V4 R6": ("v7", None, 6),
    "V7+V4 R7": ("v7", None, 7),
    "size tax R5": ("v6", "sizetax", 5), "size tax R6": ("v6", "sizetax", 6),
    "lease R5": ("v6", "lease", 5), "lease R6": ("v6", "lease", 6),
}


def build(arm, cfg, ev, ini, jo):
    rule, mode, _r = ARMS[arm]
    ruleset = ALONG if rule == "v6" else V7ARM
    if mode in ("sizetax", "lease"):
        return CureSim(cfg, ruleset, ev, ini, jo, cure=mode)
    return HandoverSim(cfg, ruleset, ev, ini, jo, mode=mode)


def score(sim, seed):
    S = sim.cfg.sectors
    live = [a for a in sim.agents if a.alive]
    n = len(live)
    H = np.zeros((n, S), dtype=np.float32)       # node x sector holdings
    for i, a in enumerate(live):
        s, e = block(a.home, a.level, sim.cfg.log2s)
        H[i, s:e] = 1
    cov = H.sum(0).astype(int)
    k = round(FRAC * n)
    rng = np.random.default_rng(seed + 7)
    lost_any, lost_sum = 0, 0
    for _ in range(DRAWS // 500):
        alive = np.ones((500, n), dtype=np.float32)
        for row in alive:
            row[rng.choice(n, k, replace=False)] = 0
        lost = ((alive @ H) == 0).sum(1)
        lost_any += int((lost > 0).sum())
        lost_sum += int(lost.sum())
    tot = comb(n, k)
    exp_lost = sum(comb(n - c, k - c) / tot for c in cov if c <= k)
    return dict(stored=int(cov.sum()), top10=top_share([1 << a.level for a in live]),
                p_loss=lost_any / DRAWS, exp_lost=float(exp_lost),
                lost_when_lost=lost_sum / lost_any if lost_any else None,
                min_copies=int(cov.min()), at5=int((cov <= 5).sum()),
                le6=int((cov <= 6).sum()), le7=int((cov <= 7).sum()),
                hist={int(c): int((cov == c).sum()) for c in np.unique(cov)})


def run(args):
    arm, seed = args
    cfg = replace(Config(seed=seed), n_agents=N, clamp_min_peers=2,
                  redundancy=ARMS[arm][2])
    ini, ev, jo = make_world(cfg, TICKS, storm_at=STORM_AT, storm_frac=FRAC)
    sim = build(arm, cfg, ev, ini, jo)
    for _ in range(STORM_AT - 1):
        sim.step()
    return dict(arm=arm, seed=seed, **score(sim, seed))


def table(rows, seeds):
    L = [f"# Per-range test: what protects against a random 40% die-off "
         f"(N = {N}; layout at t = {STORM_AT - 1}; {seeds} worlds per arm; "
         f"{DRAWS} random kills per world)", "",
         "| arm | stored | busiest 10% hold | sectors at <=5 / <=6 / <=7 "
         "copies (of 512) | lowest count | chance a 40% kill loses data "
         "(mean) | expected sectors lost | sectors lost when a loss "
         "happens (mean) |", "|---|---|---|---|---|---|---|---|"]
    for arm in ARMS:
        c = [x for x in rows if x["arm"] == arm]
        if not c:
            continue
        m = lambda f: np.mean([x[f] for x in c])
        L.append(f"| {arm} | {m('stored'):,.0f} | {100 * m('top10'):.0f}% | "
                 f"{m('at5'):.0f} / {m('le6'):.0f} / {m('le7'):.0f} | "
                 f"{m('min_copies'):.1f} | {100 * m('p_loss'):.1f}% | "
                 f"{m('exp_lost'):.3f} | "
                 f"{np.mean([x['lost_when_lost'] for x in c if x['lost_when_lost']] or [np.nan]):.1f} |")
    # What does the chance of loss follow, world by world?
    p = np.array([x["p_loss"] for x in rows])
    L += ["", "Rank correlation with the chance of loss, every world "
          f"({len(rows)}):", ""]
    for f, label in (("stored", "data stored"), ("top10", "busiest 10% share"),
                     ("at5", "sectors at 5 or fewer copies"),
                     ("le6", "sectors at 6 or fewer"),
                     ("exp_lost", "expected sectors lost (per-range spread)")):
        v = np.array([x[f] for x in rows])
        L.append(f"- {label}: rho {spearmanr(v, p).statistic:+.2f}")
    # Storage held fixed: residual of log-odds after a fit on log storage.
    st = np.log([x["stored"] for x in rows])
    lp = np.log(np.clip(p, 0.5 / DRAWS, None))
    res = lp - np.polyval(np.polyfit(st, lp, 1), st)
    L += ["", "With storage held fixed (residual of log chance after a fit "
          "on log storage), rank correlation with:", ""]
    for f, label in (("top10", "busiest 10% share"),
                     ("at5", "sectors at 5 or fewer copies"),
                     ("le6", "sectors at 6 or fewer"),
                     ("exp_lost", "expected sectors lost")):
        v = np.array([x[f] for x in rows])
        L.append(f"- {label}: rho {spearmanr(v, res).statistic:+.2f}")
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=50)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--out", default="per_range")
    a = ap.parse_args()
    work = [(arm, SEED_BASE + i) for i in range(a.seeds) for arm in ARMS]
    rows = []
    with Pool(a.procs) as p, open(os.path.join(RESULTS_DIR, a.out + ".jsonl"),
                                  "w") as fh:
        for x in p.imap_unordered(run, work):
            rows.append(x)
            fh.write(json.dumps(x) + "\n")
            fh.flush()
    L = table(rows, a.seeds)
    open(os.path.join(RESULTS_DIR, a.out + ".md"), "w",
         encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
