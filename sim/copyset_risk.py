"""
copyset_risk — how the fair-share floor changes the risk from a mass die-off.

On the code at 100 nodes, the floor evened the load (busiest 10%: ~90% -> 27%)
but raised the chance that a random 60% kill leaves some sector with no holder
(V6r+V4 8% -> 29%) while cutting how many sectors are emptied when it happens
(~200 -> ~40). This is the copyset effect (Cidon et al., "Copysets", USENIX
ATC 2013): the fewer distinct sets of holders, the rarer but larger a loss.

This settles each network with no deaths (every node starting full, as on the
code), then draws random kills of several sizes on the settled layout:
  P(any)     chance some sector has no surviving holder
  size       mean sectors emptied, when that happens
  expected   P(any) x size: sectors lost per kill, on average
  copysets   distinct sets of holders across the 512 sectors
and compares the floor's even layout with the formula for perfectly even,
aligned blocks of exactly R holders: P = 1 - (1 - f^R)^(N/R).

    python sim/copyset_risk.py [--seeds 4] [--procs 2] [--draws 5000]
"""
from __future__ import annotations
import argparse, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
import league_cost  # noqa: F401  (stands in for matplotlib if missing)
from polite_shrink import Config, make_world, block
from fly_vs_v7 import ALONG
from repair_v7 import top_share
import share_floor as sf

T = 2400
FRACS = tuple(float(x) for x in os.environ.get("FLOOR_FRACS", "0,1").split(","))
KILLS = (0.3, 0.5, 0.6, 0.7)
CONFIGS = {  # name: (kind, R)
    "V6+V4 R5": ("v6", 5),
    "V6r+V4 R5": ("real", 5),
    "V6r+V4 R6": ("real", 6),
    "V6r+V4 R7": ("real", 7),
}
OUT = os.path.join(os.path.dirname(__file__), "..", "results", os.environ.get("FLOOR_OUT", "copyset_risk") + ".md")


def layout(args):
    frac, n, name, seed = args
    kind, r = CONFIGS[name]
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2,
                  redundancy=r)
    ini, ev, jo = make_world(cfg, T + 1)
    sim = sf.FloorTri(cfg, ALONG, ev, ini, jo, mode=None)
    sim.frac = frac
    sim.real = kind == "real"
    for _ in range(T + 1):
        sim.step()
    live = [a for a in sim.agents if a.alive]
    m = np.zeros((len(live), cfg.sectors), dtype=bool)
    for i, a in enumerate(live):
        s, e = block(a.home, a.level, cfg.log2s)
        m[i, s:e] = True
    return dict(frac=frac, n=n, name=name, seed=seed, m=m,
                top=top_share([1 << a.level for a in live]),
                stored=int(m.sum()), min_cov=int(m.sum(0).min()))


def risk(m, f, draws, rng):
    n = m.shape[0]
    k = int(round(f * n))
    mi = m.astype(np.int16)
    hit, size = 0, []
    for _ in range(draws):
        alive = np.ones(n, dtype=np.int16)
        alive[rng.choice(n, k, replace=False)] = 0
        empty = int(((alive @ mi) == 0).sum())
        if empty:
            hit += 1
            size.append(empty)
    p = hit / draws
    s = float(np.mean(size)) if size else 0.0
    return p, s, p * s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=4)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--draws", type=int, default=5000)
    a = ap.parse_args()
    jobs = [(fr, n, name, s) for fr in FRACS for n in (50, 100, 200)
            for name in CONFIGS for s in range(1, a.seeds + 1)]
    with Pool(a.procs) as p:
        lays = p.map(layout, jobs)
    rng = np.random.default_rng(7)
    L = ["# Copyset effect: the fair-share floor and mass die-offs (simulator)",
         "", f"Layouts settled with no deaths (t = {T}, every node starting "
         f"full), {a.seeds} seeds per row; {a.draws} random kills per layout "
         "and kill size. Formula = perfectly even aligned blocks of exactly R "
         "holders, 1 - (1 - f^R)^(N/R).", "",
         "| N | config | floor | busiest 10% | stored | copysets | kill | "
         "P(any sector emptied) | sectors emptied, when it happens | "
         "expected sectors lost | formula P |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in (50, 100, 200):
        for name, (_k, r) in CONFIGS.items():
            for fr in FRACS:
                c = [x for x in lays if x["n"] == n and x["name"] == name
                     and x["frac"] == fr]
                cs = np.mean([len({tuple(np.nonzero(x["m"][:, j])[0])
                                   for j in range(x["m"].shape[1])})
                              for x in c])
                for f in KILLS:
                    rs = [risk(x["m"], f, a.draws, rng) for x in c]
                    pa = np.mean([q[0] for q in rs])
                    sz = np.mean([q[1] for q in rs if q[0] > 0] or [0])
                    ex = np.mean([q[2] for q in rs])
                    form = 1 - (1 - f ** r) ** (n / r)
                    L.append(f"| {n} | {name} | {fr:g} | "
                             f"{100*np.mean([x['top'] for x in c]):.0f}% | "
                             f"{np.mean([x['stored'] for x in c]):,.0f} | "
                             f"{cs:.0f} | {int(f*100)}% | {100*pa:.1f}% | "
                             f"{sz:.0f} | {ex:.1f} | {100*form:.1f}% |")
                print(L[-1], flush=True)
    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)
    print("written", OUT)


if __name__ == "__main__":
    main()
