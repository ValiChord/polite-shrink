"""
cleanup_sim — how much surplus storage builds up when nodes sleep and come
back with their data, and whether faster cleanup cuts it (Dec 2026).

V6r+V4 (real-only growth, V4 repair) at R = 6, N = 100, on/off nodes as in
onoff_sim: each node flips online/offline (mean offline spell OFF ticks,
long-run online share F). An offline node does nothing; peers stop counting
it after FORGET ticks (and may grow to cover); it returns with its data.

Cleanup variants (only shrink timing changes; the safety checks do not):
  base        shrink wait as now (shrink_k = 4 x own lag, intent wait 50)
  fast2       shrink_k = 2
  fast1       shrink_k = 1, intent wait 30
Plus the fair-share floor 0.7 on/off.

Measured from WARM: mean stored (all live nodes, asleep included) vs the
floor R x 512; sector-ticks with fewer than R online holders; sector-ticks
with no online holder; lost (no live holder at all); copies made.

Usage: python -I sim/cleanup_sim.py [--seeds N] [--procs P]
Output: results/cleanup_sim.md
"""
from __future__ import annotations
import league_cost  # noqa: F401  (stubs matplotlib)
import argparse, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world, block
from fly_vs_v7 import ALONG, RESULTS_DIR
from v6_study import SEED_BASE
import share_floor as sf

N, R, TICKS, WARM = 100, 6, 3000, 1000
F, OFF, FORGET = 0.7, 120, 48
VARIANTS = {"base": dict(), "fast2": dict(shrink_k=2.0),
            "fast1": dict(shrink_k=1.0, intent_delay=30)}
FLOORS = (0.0, 0.7)


class OnOffTri(sf.FloorTri):
    online, off_since, forget = {}, {}, FORGET

    def _setup_onoff(self, f, off, forget):
        self.online, self.off_since, self.forget = {}, {}, forget
        # (class-level defaults above only serve the base constructor)
        self.p_on = 1.0 / off
        self.p_off = self.p_on * (1 - f) / f
        self.f = f
        self.orng = np.random.default_rng(self.cfg.seed + 31337)
        self.acc = dict(stored=0.0, below=0, unavail=0, lost=0, obs=0)

    def _is_on(self, a):
        return self.online.get(a.aid, True)

    def _visible(self, a):
        return self._is_on(a) or self.t - self.off_since[a.aid] < self.forget

    def _build_declared(self):
        cfg = self.cfg
        cov = np.zeros(cfg.sectors, dtype=np.int16)
        lvl = np.full(len(self.agents), -1, dtype=np.int8)
        for a in self.agents:
            if a.alive and self._visible(a):
                s, e = block(a.home, a.declared, cfg.log2s)
                cov[s:e] += 1
                lvl[a.aid] = a.declared
        return cov, lvl

    def _decide(self, a):
        if self._is_on(a):
            super()._decide(a)

    def _execute_intent(self, a):
        if self._is_on(a):
            super()._execute_intent(a)
        else:
            a.intent_at = -1

    def _flip(self):
        r = self.orng.random(len(self.agents))
        for a in self.agents:
            on = self._is_on(a)
            if on and r[a.aid] < self.p_off:
                self.online[a.aid] = False
                self.off_since[a.aid] = self.t
                a.intent_at = -1
                if a.sync_until >= 0:
                    a.sync_until = a.sync_target = -1
                getattr(self, "gint", {}).pop(a.aid, None)
            elif not on and r[a.aid] < self.p_on:
                self.online[a.aid] = True

    def step(self):
        if self.t == 0:
            r = self.orng.random(len(self.agents))
            for a in self.agents:
                if r[a.aid] >= self.f:
                    self.online[a.aid] = False
                    self.off_since[a.aid] = 0
        else:
            self._flip()
        super().step()
        if self.t - 1 >= WARM:
            S = self.cfg.sectors
            on = np.zeros(S, np.int16); allc = np.zeros(S, np.int16)
            for a in self.agents:
                if a.alive:
                    s, e = block(a.home, a.level, self.cfg.log2s)
                    allc[s:e] += 1
                    if self._is_on(a):
                        on[s:e] += 1
            ac = self.acc
            ac["stored"] += float(allc.sum())
            ac["below"] += int((on < self.cfg.redundancy).sum())
            ac["unavail"] += int((on == 0).sum())
            ac["lost"] += int((allc == 0).sum())
            ac["obs"] += 1


def run(args):
    var, floor, seed = args
    cfg = replace(Config(seed=seed), n_agents=N, clamp_min_peers=2,
                  redundancy=R, **VARIANTS[var])
    ini, ev, jo = make_world(cfg, TICKS)
    sim = OnOffTri(cfg, ALONG, ev, ini, jo, mode=None)
    sim.late, sim.loss, sim.real, sim.frac = 0, 0.0, True, floor
    sim._setup_onoff(F, OFF, FORGET)
    for _ in range(TICKS):
        sim.step()
    ac = sim.acc
    return dict(var=var, floor=floor, seed=seed,
                stored=ac["stored"] / ac["obs"], below=ac["below"],
                unavail=ac["unavail"], lost=ac["lost"], copied=sim.sync_cost)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=4)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    work = [(v, fl, SEED_BASE + i) for v in VARIANTS for fl in FLOORS
            for i in range(a.seeds)]
    with Pool(a.procs) as pool:
        rows = pool.map(run, work)
    floor_st = R * 512
    L = ["# Faster cleanup after sleeping nodes return (simulator)", "",
         f"V6r+V4, R = {R}, N = {N}, {a.seeds} seeds; nodes online {F:.0%} of "
         f"the time, mean offline spell {OFF} ticks, peers forget after "
         f"{FORGET}; measured t >= {WARM} to {TICKS}. Stored includes asleep "
         f"nodes; floor = {floor_st}.", "",
         "| cleanup | floor | stored (x floor) | below R online (sector-ticks) | "
         "no online holder | lost | copies made |", "|---|---|---|---|---|---|---|"]
    for v in VARIANTS:
        for fl in FLOORS:
            c = [x for x in rows if x["var"] == v and x["floor"] == fl]
            mu = lambda k: float(np.mean([x[k] for x in c]))
            L.append(f"| {v} | {fl} | {mu('stored'):,.0f} ({mu('stored')/floor_st:.2f}x) | "
                     f"{mu('below'):,.0f} | {mu('unavail'):,.0f} | "
                     f"{sum(x['lost'] for x in c)} | {mu('copied'):,.0f} |")
    out = "\n".join(L) + "\n"
    open(os.path.join(RESULTS_DIR, "cleanup_sim.md"), "w", encoding="utf-8").write(out)
    print(out)


if __name__ == "__main__":
    main()
