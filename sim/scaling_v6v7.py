"""
scaling_v6v7 — how do V6+V4 and V7+V4 scale with network size?
(December 2026; lead C3 of docs/cross_field_scan/openai_screen.md)

Same simulator and rules as repair_v7.py (V6+alongside and V7, both with
V4 repair), R = 5, a fixed ring of 512 sectors, small-network clamp 2 (as
the real-code test), N = 12, 25, 50, 100, 200, 400. Each run starts from
the full ring, settles, then 40% are killed at STORM_AT.

Measured per run:
  startup   ticks from the start until the resize rate settles
            (ext_common.settle_tick, rate N/200 per tick, held 300 ticks,
            the criterion of scale_sim.py)
  back      ticks after the storm until no sector is below R
  resettle  ticks after the storm until the resize rate settles again
  stored    sectors held just before the storm (floor N... = 512 * R)
  loss      any sector with no holder after the storm

The question from the screen: does settle time grow like log N (the
"fast" class of coordinate-wise random processes) or like a power of N?

Usage: python sim/scaling_v6v7.py [--seeds N] [--procs P]
Output: results/scaling_v6v7.md, results/scaling_v6v7.jsonl
"""
from __future__ import annotations
import argparse, json, os, time
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world
from fly_vs_v7 import ALONG, V7ARM, RESULTS_DIR
from repair_v7 import R7S, top_share
from ext_common import settle_tick
from v6_study import SEED_BASE

NS = (12, 25, 50, 100, 200, 400)
STORM_AT, TICKS = 2500, 5000
RULES = ("V6+V4", "V7+V4")


def run(args):
    n, rule, seed = args
    t0 = time.time()
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2)
    ini, ev, jo = make_world(cfg, TICKS, storm_at=STORM_AT, storm_frac=0.40)
    sim = R7S(cfg, ALONG if rule == "V6+V4" else V7ARM, ev, ini, jo,
              repair=True)
    pre_stored = pre_top = None
    for t in range(TICKS):
        if t == STORM_AT - 1:
            alive = [a for a in sim.agents if a.alive]
            pre_stored = int(sum(1 << a.level for a in alive))
            pre_top = top_share([1 << a.level for a in alive])
        sim.step()
    m = sim.m
    rate = n / 200
    st = settle_tick(m.resizes, 0, rate=rate)
    rs = settle_tick(m.resizes, STORM_AT, rate=rate)
    under = np.array(m.frac_under) * cfg.sectors
    after = under[STORM_AT:]
    nz = np.nonzero(after)[0]
    back = None if len(nz) and nz[-1] == len(after) - 1 else \
        (int(nz[-1]) + 1 if len(nz) else 0)
    return dict(n=n, rule=rule, seed=seed,
                startup=st, startup_ok=st is not None and st < STORM_AT,
                back=back,
                resettle=(rs - STORM_AT) if rs is not None else None,
                stored=pre_stored, top10=pre_top,
                exposure=int(after.sum()),
                loss=bool(np.array(m.held_zero)[STORM_AT:].sum() > 0),
                resizes_per_agent=float(np.sum(m.resizes) / n),
                wall_s=round(time.time() - t0, 1))


def fit(ns, ys):
    """Least squares of y on log N and of log y on log N; returns
    (a, b, r2) for y = a + b ln N and (c, p, r2) for y = c N^p."""
    ns, ys = np.asarray(ns, float), np.asarray(ys, float)
    out = []
    for x, y in ((np.log(ns), ys), (np.log(ns), np.log(ys))):
        b, a = np.polyfit(x, y, 1)
        r2 = 1 - np.sum((y - (a + b * x)) ** 2) / np.sum((y - y.mean()) ** 2)
        out.append((a, b, r2))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--ns", type=str, default=",".join(map(str, NS)))
    a = ap.parse_args()
    ns = [int(x) for x in a.ns.split(",")]
    work = [(n, r, SEED_BASE + i) for n in ns for r in RULES
            for i in range(a.seeds)]
    with Pool(a.procs) as pool:
        rows = pool.map(run, work)
    with open(os.path.join(RESULTS_DIR, "scaling_v6v7.jsonl"), "w") as fh:
        for x in rows:
            fh.write(json.dumps(x) + "\n")
    L = [f"# Scaling of V6+V4 and V7+V4 with N ({a.seeds} seeds per row; "
         f"R = 5; ring 512; clamp 2; 40% killed at t = {STORM_AT}; run to "
         f"t = {TICKS})", "",
         "| N | rule | startup settle (median ticks) | back at R after storm "
         "(median) | resettle after storm (median) | never back | any loss | "
         "stored before storm | busiest 10% | resizes/agent |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    med = lambda v: float(np.median(v)) if v else float("nan")
    for r in RULES:
        for n in ns:
            c = [x for x in rows if x["n"] == n and x["rule"] == r]
            su = [x["startup"] for x in c if x["startup_ok"]]
            bk = [x["back"] for x in c if x["back"] is not None]
            rs = [x["resettle"] for x in c if x["resettle"] is not None]
            L.append(
                f"| {n} | {r} | {med(su):.0f} ({len(su)}/{len(c)} settled) | "
                f"{med(bk):.0f} | {med(rs):.0f} ({len(rs)}/{len(c)}) | "
                f"{sum(x['back'] is None for x in c)} | "
                f"{sum(x['loss'] for x in c)} | "
                f"{np.mean([x['stored'] for x in c]):,.0f} | "
                f"{100*np.mean([x['top10'] for x in c]):.0f}% | "
                f"{np.mean([x['resizes_per_agent'] for x in c]):.1f} |")
    L += ["", "Fits of the medians against N (y = a + b ln N, and y = c N^p):", ""]
    for r in RULES:
        for key in ("startup", "back", "resettle"):
            pts = []
            for n in ns:
                c = [x for x in rows if x["n"] == n and x["rule"] == r]
                v = [x[key] for x in c if x[key] is not None
                     and (key != "startup" or x["startup_ok"])]
                if v and np.median(v) > 0:
                    pts.append((n, float(np.median(v))))
            if len(pts) >= 3:
                (a1, b1, r1), (a2, p2, r2) = fit(*zip(*pts))
                L.append(f"- {r} {key}: log fit b = {b1:.1f} ticks per e-fold "
                         f"(R^2 {r1:.2f}); power fit p = {p2:.2f} (R^2 {r2:.2f})")
    md = os.path.join(RESULTS_DIR, "scaling_v6v7.md")
    open(md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
