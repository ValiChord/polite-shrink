"""
stale_guard — can a liveness probe before each shrink stop survivors from
dropping the last copy after a die-off? (December 2026)

Found in results/scaling_loss_check.md: after a 40% die-off, survivors whose
view was 22-24 ticks old still saw 6-10 copies of their block, passed the
shrink re-check, and dropped data of which only 1-3 copies were alive.

Guard (probe): just before executing a shrink, the node contacts the nodes
its view counts as holding the half it is about to drop, and counts only
those that answer (alive now). It drops only if, with every racer also
counted as gone (the V6 re-check), the answering holders alone still give
R copies. On kitsune2 this is one request per counted holder, at shrink
time only.

Arms: V6+V4 and V7+V4 (as repair_v7.py / scaling_v6v7.py), guard off/on.
N = 50, 100, 200; R = 5; ring 512; clamp 2; 40% killed at t = 2500.
Seeds are the scaling seeds (920000 + i), so seed 920005 at N = 100 is the
traced stale-picture loss.

Measured: runs losing data (split: at the kill tick / later), unsafe shrinks
(after the shrink, fewer than R live holders of a dropped sector), shrinks
blocked by the probe, probes sent, start-up settle, back at R after the
storm, stored before the storm.

Usage: python sim/stale_guard.py [--seeds N] [--procs P]
Output: results/stale_guard.md, results/stale_guard.jsonl
"""
from __future__ import annotations
import argparse, json, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world, block, vacate_half
from fly_vs_v7 import ALONG, V7ARM, RESULTS_DIR
from repair_v7 import R7S
from ext_common import settle_tick
from v6_study import SEED_BASE

STORM_AT, TICKS = 2500, 4000
NS = (50, 100, 200)
RULES = ("V6+V4", "V7+V4")


class GuardSim(R7S):
    def __init__(self, *a, guard=False, **kw):
        super().__init__(*a, **kw)
        self.guard = guard
        self.blocked = self.probes = self.unsafe = 0

    def _do_shrink(self, a):
        cfg = self.cfg
        vs, ve = vacate_half(a.home, a.level, cfg.log2s)
        if self.guard:
            _cov, lvl, _icov, ilist = self._view(a)
            live = np.zeros(ve - vs, dtype=np.int32)
            for b in self.agents:
                if b.aid == a.aid or b.aid >= len(lvl) or lvl[b.aid] < 0:
                    continue
                s, e = block(b.home, int(lvl[b.aid]), cfg.log2s)
                lo, hi = max(vs, s), min(ve, e)
                if lo < hi:
                    self.probes += 1
                    if b.alive:
                        live[lo - vs:hi - vs] += 1
            for aid2, s2, e2 in ilist:
                if aid2 == a.aid:
                    continue
                lo, hi = max(vs, s2), min(ve, e2)
                if lo < hi:
                    live[lo - vs:hi - vs] -= 1
            if int(live.min()) < cfg.redundancy:
                self.blocked += 1
                a.intent_at = -1
                a.shrink_acc = 0
                self.cancels += 1
                if a.decl_level >= 0:
                    a.decl_level = -1
                    self.publishes += 1
                return
        super()._do_shrink(a)
        held = self._build_held()
        if int(held[vs:ve].min()) < cfg.redundancy:
            self.unsafe += 1


def run(args):
    n, rule, guard, seed = args
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2)
    ini, ev, jo = make_world(cfg, TICKS, storm_at=STORM_AT, storm_frac=0.40)
    sim = GuardSim(cfg, ALONG if rule == "V6+V4" else V7ARM, ev, ini, jo,
                   repair=True, guard=guard)
    stored = None
    unsafe_pre = 0
    for t in range(TICKS):
        if t == STORM_AT - 1:
            stored = int(sum(1 << a.level for a in sim.agents if a.alive))
            unsafe_pre = sim.unsafe
        sim.step()
    m = sim.m
    hz = np.array(m.held_zero)
    after = hz[STORM_AT:]
    nz = np.nonzero(after)[0]
    under = np.array(m.frac_under) * cfg.sectors
    ua = under[STORM_AT:]
    unz = np.nonzero(ua)[0]
    back = None if len(unz) and unz[-1] == len(ua) - 1 else \
        (int(unz[-1]) + 1 if len(unz) else 0)
    st = settle_tick(m.resizes, 0, rate=n / 200)
    return dict(n=n, rule=rule, guard=guard, seed=seed,
                loss=bool(len(nz)), loss_at_kill=bool(after[0] > 0),
                loss_later=bool(len(nz) and (after[0] == 0 or
                                             after.max() > after[0])),
                unsafe_before=unsafe_pre, unsafe_after=sim.unsafe - unsafe_pre,
                blocked=sim.blocked, probes=sim.probes,
                startup=st if st is not None and st < STORM_AT else None,
                back=back, stored=stored)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=40)
    ap.add_argument("--procs", type=int, default=2)
    a = ap.parse_args()
    work = [(n, r, g, SEED_BASE + i) for n in NS for r in RULES
            for g in (False, True) for i in range(a.seeds)]
    with Pool(a.procs) as pool:
        rows = pool.map(run, work)
    with open(os.path.join(RESULTS_DIR, "stale_guard.jsonl"), "w") as fh:
        for x in rows:
            fh.write(json.dumps(x) + "\n")
    med = lambda v: float(np.median(v)) if v else float("nan")
    L = [f"# Liveness probe before shrinking ({a.seeds} seeds per row; R = 5; "
         f"ring 512; clamp 2; 40% killed at t = {STORM_AT}; run to t = {TICKS})",
         "",
         "| N | rule | probe | runs losing data (at kill / later) | unsafe shrinks "
         "before storm / after (total) | shrinks blocked | probes per node | "
         "start-up settle (median; settled) | back at R (median) | stored |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for n in NS:
        for r in RULES:
            for g in (False, True):
                c = [x for x in rows if x["n"] == n and x["rule"] == r
                     and x["guard"] == g]
                su = [x["startup"] for x in c if x["startup"] is not None]
                bk = [x["back"] for x in c if x["back"] is not None]
                L.append(
                    f"| {n} | {r} | {'on' if g else 'off'} | "
                    f"{sum(x['loss'] for x in c)} ({sum(x['loss_at_kill'] for x in c)}"
                    f" / {sum(x['loss_later'] for x in c)}) | "
                    f"{sum(x['unsafe_before'] for x in c)} / "
                    f"{sum(x['unsafe_after'] for x in c)} | "
                    f"{sum(x['blocked'] for x in c)} | "
                    f"{np.mean([x['probes'] for x in c]) / n:.1f} | "
                    f"{med(su):.0f} ({len(su)}/{len(c)}) | {med(bk):.0f} | "
                    f"{np.mean([x['stored'] for x in c]):,.0f} |")
    md = os.path.join(RESULTS_DIR, "stale_guard.md")
    open(md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
