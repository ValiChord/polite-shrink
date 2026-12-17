"""
share_floor — a fair-share floor for shrinking, in the simulator.

Why: on the kitsune2 code at 100 nodes, V6r+V4 settled with the busiest 10%
of nodes holding 60-94% of all copies and a typical node holding 1 sector.
The per-node diagnostic (17 Dec 2026) showed why: nodes that won their first
shrink races kept halving, all the way down to one sector, while nodes whose
intents kept being cancelled were left wide, and some had to grow back. No
rule stops a node shrinking far below its fair share.

The floor: a node does not shrink if its arc after the shrink would be smaller
than FRAC x (ring x R / visible nodes), the share each node would hold if the
load were even. "Visible nodes" is counted from the node's own stale view,
as the code would. FRAC = 0 is today's rule.

Two parts:
  balance   no deaths, every node starting full (as on the code): busiest
            10%'s share, median node, stored and copies made, at
            N = 50, 100, 200, for V6+V4 (R 5) and V6r+V4 (R 6).
  scenarios the three_rules.py worlds at N = 200 (late-detected 30% storm,
            churn, 50/50 split): data loss, time below 5, storage, copying.

    python sim/share_floor.py [--seeds 4] [--procs 2]
"""
from __future__ import annotations
import argparse, os, sys
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
import league_cost  # noqa: F401  (stands in for matplotlib if missing)
from polite_shrink import Config, make_world
from fly_vs_v7 import ALONG
import three_rules as tr
from repair_v7 import top_share

FRACS = tuple(float(x) for x in os.environ.get("FLOOR_FRACS", "0,0.5,1").split(","))
BAL_T = 2400
OUT = os.path.join(os.path.dirname(__file__), "..", "results", os.environ.get("FLOOR_OUT", "share_floor") + ".md")


class FloorTri(tr.TriSim):
    frac = 0.0
    floor_blocks = 0

    def _decide(self, a):
        if self.frac > 0 and a.level > 0:
            _cov, lvl, _icov, _il = self._view(a)
            visible = max(int((lvl[:len(self.agents)] >= 0).sum()), 1)
            share = self.cfg.sectors * self.cfg.redundancy / visible
            if (1 << (a.level - 1)) < self.frac * share:
                base = self.cfg
                self.cfg = replace(base, shrink_k=1e9)   # no shrink this epoch
                try:
                    super()._decide(a)
                finally:
                    self.cfg = base
                if a.shrink_acc > 0:
                    self.floor_blocks += 1
                return
        super()._decide(a)


tr.TriSim = FloorTri          # three_rules.run builds TriSim by name
tr.RULES = {"V6+V4 R5": ("v6", 5), "V6r+V4 R6": ("real", 6)}
RULE_KIND = tr.RULES
SCENS = ("late24", "churn", "split5050")


def balance(args):
    frac, n, rule, seed = args
    kind, r = RULE_KIND[rule]
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2,
                  redundancy=r)
    ini, ev, jo = make_world(cfg, BAL_T + 1)
    sim = FloorTri(cfg, ALONG, ev, ini, jo, mode=None)
    sim.frac = frac
    sim.real = kind == "real"
    below = 0
    for _ in range(BAL_T + 1):
        sim.step()
        below += int((sim._last_held < r).sum()) if sim._last_held is not None else 0
    sizes = [1 << a.level for a in sim.agents if a.alive]
    return dict(frac=frac, n=n, rule=rule, seed=seed, top=top_share(sizes),
                med=float(np.median(sizes)), stored=sum(sizes),
                copied=sim.sync_cost, below=below,
                zero=int(np.array(sim.m.held_zero).sum()))


def scenario(args):
    frac, scen, rule, seed = args
    FloorTri.frac = frac
    out = tr.run((scen, rule, seed))
    out["frac"] = frac
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=4)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    seeds = list(range(1, a.seeds + 1))
    bal_jobs = [(f, n, rule, s) for f in FRACS for n in (50, 100, 200)
                for rule in RULE_KIND for s in seeds]
    sc_jobs = [(f, sc, rule, s) for f in FRACS for sc in SCENS
               for rule in RULE_KIND for s in [tr.SEED_BASE + x for x in seeds]]
    with Pool(a.procs) as p:
        bal = p.map(balance, bal_jobs)
        print("balance done", flush=True)
        scn = p.map(scenario, sc_jobs)
    L = ["# Fair-share floor, in the simulator", "",
         f"Floor = FRAC x ring x R / visible nodes; FRAC 0 = today's rule. "
         f"{a.seeds} seeds per cell.", "",
         f"## No deaths, every node starting full (t = {BAL_T})", "",
         "| N | rule | FRAC | busiest 10% hold | median node | stored | "
         "copies made | sector-ticks below R | sector-ticks with no copy |",
         "|---|---|---|---|---|---|---|---|---|"]
    for n in (50, 100, 200):
        for rule in RULE_KIND:
            for f in FRACS:
                c = [x for x in bal if x["n"] == n and x["rule"] == rule
                     and x["frac"] == f]
                m = lambda k: np.mean([x[k] for x in c])
                L.append(f"| {n} | {rule} | {f} | {100*m('top'):.0f}% | "
                         f"{np.median([x['med'] for x in c]):.0f} | "
                         f"{m('stored'):,.0f} | {m('copied'):,.0f} | "
                         f"{m('below'):,.0f} | {m('zero'):,.0f} |")
    L += ["", "## Scenarios (N = 200; three_rules.py worlds)", "",
          "| scenario | rule | FRAC | runs losing data | sector-ticks below 5 "
          "| stored before / peak / end | copied after event |",
          "|---|---|---|---|---|---|---|"]
    for sc in SCENS:
        for rule in RULE_KIND:
            for f in FRACS:
                c = [x for x in scn if x["scen"] == sc and x["rule"] == rule
                     and x["frac"] == f]
                m = lambda k: np.mean([x[k] for x in c])
                L.append(f"| {sc} | {rule} | {f} | "
                         f"{sum(x['loss'] for x in c)}/{len(c)} | "
                         f"{m('below5_ticks'):,.0f} | {m('stored_t0'):,.0f} / "
                         f"{m('stored_peak'):,.0f} / {m('stored_end'):,.0f} | "
                         f"{m('copied_after'):,.0f} |")
    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)
    print(text)


if __name__ == "__main__":
    main()
