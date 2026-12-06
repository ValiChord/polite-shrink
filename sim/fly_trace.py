"""
fly_trace — why does V6 re-fetch about three times as much as the fly rule?

Re-fetching (sync cost) is counted only when a node grows. So every grow is
classified at the moment it starts, from the grower's own (stale) view:

  clamp    the small-network clamp sent it to full arc
  real     the half it is about to fetch really is below R as declared
  intent   declared copies are >= R; it is below R only after subtracting
           nodes that have ANNOUNCED a vacate but not yet left

An "intent" grow is the polite rule working as designed when the announcer
then leaves. It is wasted re-fetching when the announcer later cancels or is
still waiting. The question is which kind of grow V6 makes more of.

Usage: python sim/fly_trace.py [--seeds N] [--procs P]
Output: results/fly_trace.md
"""
from __future__ import annotations
import argparse
import os
from multiprocessing import Pool
import numpy as np
from polite_shrink import V6, Config, Sim, make_world, sibling_half, vacate_half
from fly_study import FLY, P0, FlySim, RESULTS_DIR
from v6_study import SCEN_A, SEED_BASE, TICKS


class TraceMixin:
    def _tr(self):
        if not hasattr(self, "_trace"):
            self._trace = {"clamp": [0, 0], "real": [0, 0], "intent": [0, 0],
                           "waits": 0, "pending_ticks": 0, "max_pending": 0,
                           "intent_sectors_held_by_waiters": 0}
        return self._trace

    def _start_grow(self, a):
        tr = self._tr()
        cfg = self.cfg
        cov, lvl, icov, ilist = self._view(a)
        added = (1 << a.level) if a.level < cfg.log2s - 1 else \
                (cfg.sectors - (1 << a.level))
        visible = int((lvl[:len(self.agents)] >= 0).sum())
        if visible < cfg.clamp_min_peers:
            kind = "clamp"
        else:
            ws, we = sibling_half(a.home, a.level, cfg.log2s)
            kind = "real" if cov[ws:we].min() < cfg.redundancy else "intent"
        tr[kind][0] += 1
        tr[kind][1] += added
        super()._start_grow(a)

    def _execute_intent(self, a):
        before = a.intent_at
        super()._execute_intent(a)
        if a.intent_at == self.t + 1 and before == self.t:
            self._tr()["waits"] += 1

    def step(self):
        super().step()
        n = sum(1 for a in self.agents if a.alive and a.intent_at >= self.t)
        tr = self._tr()
        tr["pending_ticks"] += n
        tr["max_pending"] = max(tr["max_pending"], n)
        ic = self.icov_h[(self.t - 1) % self.H]
        tr["stack_ticks"] = tr.get("stack_ticks", 0) + int((ic >= 2).sum())


class HearMixin:
    """V6 with only Fly's HEAR: do not announce over ANY visible racer
    (V6 holds off only for a lower id). Count, WAIT and ids otherwise as V6."""
    def _yields(self, a, ilist):
        if a.level <= 0:
            return False
        vs, ve = vacate_half(a.home, a.level, self.cfg.log2s)
        return any(aid2 != a.aid and max(vs, s2) < min(ve, e2)
                   for aid2, s2, e2 in ilist)


class RiseMixin:
    """V6 with only Fly's RISE: V6's YIELD, then announce with a probability
    starting at P0 and doubling each eligible epoch."""
    def _yields(self, a, ilist):
        if super()._yields(a, ilist):
            return True
        if not hasattr(self, "_rp"):
            self._rp, self._rrng = {}, np.random.default_rng(self.cfg.seed + 8008)
        pa = self._rp.get(a.aid, P0)
        if self._rrng.random() < pa:
            self._rp[a.aid] = P0
            return False
        self._rp[a.aid] = min(1.0, 2 * pa)
        return True


class V6Trace(TraceMixin, Sim):
    pass


class HearTrace(TraceMixin, HearMixin, Sim):
    pass


class RiseTrace(TraceMixin, RiseMixin, Sim):
    pass


class FlyTrace(TraceMixin, FlySim):
    pass


RULES = {"V6": (V6Trace, V6), "V6+HEAR": (HearTrace, V6),
         "V6+RISE": (RiseTrace, V6), "Fly": (FlyTrace, FLY)}


def run(args):
    scen, rule, seed = args
    cfg = Config(seed=seed)
    initial, events, joins = make_world(cfg, TICKS, **SCEN_A[scen])
    cls, v = RULES[rule]
    sim = cls(cfg, v, events, initial, joins)
    m = sim.run(TICKS)
    tr = sim._tr()
    cs = np.array(m.cum_sync)
    return {"scen": scen, "rule": rule, "seed": seed, **tr,
            "sync": int(cs[-1]), "sync_first300": int(cs[299]),
            "sync_first1500": int(cs[1499]),
            "announces": sim.announces, "cancels": sim.cancels,
            "level_300": float(np.mean(m.mean_level[290:300])),
            "level_end": float(np.mean(m.mean_level[-300:]))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=12)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    work = [(s, r, SEED_BASE + i) for s in SCEN_A for r in RULES
            for i in range(a.seeds)]
    with Pool(a.procs) as pool:
        rows = list(pool.imap_unordered(run, work))
    L = ["# Where the re-fetching comes from: V6 against the fly rule", "",
         f"{a.seeds} seeds per cell (from {SEED_BASE}), N = 200, {TICKS} ticks. "
         "Means per run. Grows are classified from the grower's own view when "
         "it starts: *real* = declared copies below R; *intent* = declared "
         "copies at least R, below R only after subtracting announced vacates; "
         "*clamp* = small-network clamp.", "",
         "| scenario | rule | sync total | sync by t=300 | real grows (sectors) | "
         "intent grows (sectors) | clamp (sectors) | announces | cancels | "
         "WAIT ticks | mean pending intents | sectors under 2+ intents | level t=300 | level end |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in SCEN_A:
        for r in RULES:
            c = [x for x in rows if x["scen"] == s and x["rule"] == r]
            mu = lambda f: float(np.mean([f(x) for x in c]))
            L.append(
                f"| {s} | **{r}** | {mu(lambda x: x['sync']):,.0f} | "
                f"{mu(lambda x: x['sync_first300']):,.0f} | "
                f"{mu(lambda x: x['real'][0]):.0f} ({mu(lambda x: x['real'][1]):,.0f}) | "
                f"{mu(lambda x: x['intent'][0]):.0f} ({mu(lambda x: x['intent'][1]):,.0f}) | "
                f"{mu(lambda x: x['clamp'][1]):,.0f} | "
                f"{mu(lambda x: x['announces']):,.0f} | {mu(lambda x: x['cancels']):,.0f} | "
                f"{mu(lambda x: x['waits']):,.0f} | "
                f"{mu(lambda x: x['pending_ticks']) / TICKS:.1f} | "
                f"{mu(lambda x: x['stack_ticks']) / TICKS:.1f} | "
                f"{mu(lambda x: x['level_300']):.2f} | {mu(lambda x: x['level_end']):.2f} |")
    out = os.path.join(RESULTS_DIR, "fly_trace.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
