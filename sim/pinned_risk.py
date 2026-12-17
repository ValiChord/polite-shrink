"""
pinned_risk — the fair-share floor plus a few pinned (always full) nodes.

The floor (0.7) evens the load, which makes a mass die-off more likely to
empty some sector, though it empties far fewer (copyset effect; see
results/copyset_risk_07.md). A few pinned nodes that always hold the whole
ring are shared by every sector, like the full nodes of a lopsided layout,
so they might give an even load AND rare losses. This settles each layout
(no deaths, every node starting full) with K pinned nodes, then draws random
kills two ways: pinned nodes die like any other ("pinned can die"), and
pinned nodes never die, e.g. servers in another place ("pinned survive").

    python sim/pinned_risk.py [--seeds 4] [--procs 2] [--draws 5000]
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
FRAC = 0.7
PINS = (0, 2, 3, 5)
KILLS = (0.5, 0.6, 0.7)
CONFIGS = {"V6+V4 R5": ("v6", 5), "V6r+V4 R6": ("real", 6)}
OUT = os.path.join(os.path.dirname(__file__), "..", "results", "pinned_risk.md")


class PinnedTri(sf.FloorTri):
    pinned: frozenset = frozenset()

    def _decide(self, a):
        if a.aid in self.pinned:
            base = self.cfg
            self.cfg = replace(base, shrink_k=1e9)   # never shrink
            try:
                super(sf.FloorTri, self)._decide(a)
            finally:
                self.cfg = base
            return
        super()._decide(a)


def layout(args):
    k, n, name, seed = args
    kind, r = CONFIGS[name]
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2,
                  redundancy=r)
    ini, ev, jo = make_world(cfg, T + 1)
    sim = PinnedTri(cfg, ALONG, ev, ini, jo, mode=None)
    sim.frac = FRAC
    sim.real = kind == "real"
    # Pin k agents spread evenly through the id order.
    ids = sorted(a.aid for a in sim.agents)
    sim.pinned = frozenset(ids[i * len(ids) // k] for i in range(k)) if k else frozenset()
    for _ in range(T + 1):
        sim.step()
    live = [a for a in sim.agents if a.alive]
    m = np.zeros((len(live), cfg.sectors), dtype=bool)
    pin = np.array([a.aid in sim.pinned for a in live])
    for i, a in enumerate(live):
        s, e = block(a.home, a.level, cfg.log2s)
        m[i, s:e] = True
    others = [1 << a.level for a in live if a.aid not in sim.pinned]
    return dict(k=k, n=n, name=name, seed=seed, m=m, pin=pin,
                top=top_share(others), stored=int(m.sum()),
                med=float(np.median(others)), full=int(sum(x == cfg.sectors for x in others)))


def risk(m, pin, f, spare_pinned, draws, rng):
    n = m.shape[0]
    k = int(round(f * n))
    pool = np.nonzero(~pin)[0] if spare_pinned else np.arange(n)
    k = min(k, len(pool))
    mi = m.astype(np.int16)
    hit, size = 0, []
    for _ in range(draws):
        alive = np.ones(n, dtype=np.int16)
        alive[rng.choice(pool, k, replace=False)] = 0
        empty = int(((alive @ mi) == 0).sum())
        if empty:
            hit += 1
            size.append(empty)
    p = hit / draws
    return p, (float(np.mean(size)) if size else 0.0), p * (np.mean(size) if size else 0.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=4)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--draws", type=int, default=5000)
    a = ap.parse_args()
    jobs = [(k, n, name, s) for k in PINS for n in (100, 200)
            for name in CONFIGS for s in range(1, a.seeds + 1)]
    with Pool(a.procs) as p:
        lays = p.map(layout, jobs)
    rng = np.random.default_rng(11)
    L = ["# Fair-share floor (0.7) plus K pinned full nodes (simulator)", "",
         f"Layouts settled with no deaths (t = {T}), {a.seeds} seeds per row, "
         f"{a.draws} random kills per layout, kill size and mode. Busiest 10% "
         "and median are over the unpinned nodes. 'can die': pinned nodes are "
         "killed like any other; 'survive': kills fall only on unpinned nodes.",
         "", "| N | config | pinned | busiest 10% (unpinned) | median | other "
         "full nodes | stored | kill | mode | P(any sector emptied) | "
         "sectors emptied, when it happens | expected sectors lost |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for n in (100, 200):
        for name in CONFIGS:
            for k in PINS:
                c = [x for x in lays if x["n"] == n and x["name"] == name
                     and x["k"] == k]
                for f in KILLS:
                    for spare in ((False, True) if k else (False,)):
                        rs = [risk(x["m"], x["pin"], f, spare, a.draws, rng)
                              for x in c]
                        pa = np.mean([q[0] for q in rs])
                        sz = np.mean([q[1] for q in rs if q[0] > 0] or [0])
                        ex = np.mean([q[2] for q in rs])
                        L.append(
                            f"| {n} | {name} | {k} | "
                            f"{100*np.mean([x['top'] for x in c]):.0f}% | "
                            f"{np.median([x['med'] for x in c]):.0f} | "
                            f"{np.mean([x['full'] for x in c]):.1f} | "
                            f"{np.mean([x['stored'] for x in c]):,.0f} | "
                            f"{int(f*100)}% | {'survive' if spare else 'can die'} | "
                            f"{100*pa:.1f}% | {sz:.0f} | {ex:.1f} |")
                        print(L[-1], flush=True)
    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)
    print("written", OUT)


if __name__ == "__main__":
    main()
