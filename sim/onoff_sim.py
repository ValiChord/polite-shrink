"""
onoff_sim — nodes that go offline and come back.

Every other study treats a node as alive or dead for good. Real Holochain
nodes are often laptops and phones: they go offline and return WITH their
data. That separates two things the other studies merge:

  lost         no live node holds the sector at all (durability)
  unavailable  holders exist, but none is online right now (what a user
               feels: a record that will not load at this moment)

Model. Each node flips between online and offline as a two-state Markov
chain: the mean offline spell is OFF ticks and the long-run online fraction
is f. The flips are drawn identically for every rule, so all rules face the
same comings and goings. An offline node makes no decisions; a pending
shrink or grow is abandoned. Peers keep counting an offline node as present
for FORGET ticks (they have not noticed yet), then drop it from their view
of coverage, which may make them grow to cover for it. When it returns it
still holds its data and is counted again at once.

  FORGET = 48     peers notice an absence within about two gossip lags
  FORGET = never  sharding ignores whether a holder is online

Metrics are taken over t >= WARM (after start-up settles):
  unavailable  share of sector-ticks with no online holder = the chance a
               given record cannot be loaded at a random moment
  bad ticks    share of ticks on which at least one sector is unavailable
  lost         sector-ticks with no live holder at all
  stored, re-fetch as before

Usage: python sim/onoff_sim.py [--seeds N] [--procs P]
Output: results/onoff_summary.md, results/onoff_cells.jsonl
"""
from __future__ import annotations
import argparse
import json
import os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, Sim, block, make_world
from fly_vs_v7 import V7S, V7ARM, ALONG, RESULTS_DIR
from v6_study import SEED_BASE

TICKS = 3000
WARM = 1000
NEVER = 10**9
OUT = os.path.join(RESULTS_DIR, "onoff_cells.jsonl")
SCEN = {"steady": {}, "churn": dict(churn_from=1200, churn_death_p=0.0004)}
RULES = [("V6+alongside", 5), ("V7", 5), ("V7", 8)]
FRACS = (0.9, 0.7, 0.5)
OFFS = (60, 600)
FORGETS = (48, NEVER)


class OnOff(V7S):
    def __init__(self, cfg, arm, events, initial, joins, f, off, forget):
        self.online, self.off_since = {}, {}
        self.forget = forget
        super().__init__(cfg, arm, events, initial, joins)
        self.f = f
        self.p_on = 1.0 / off                       # offline -> online
        self.p_off = self.p_on * (1 - f) / f        # online -> offline
        self.orng = np.random.default_rng(cfg.seed + 31337)
        self.unavail = self.lost = self.bad = self.obs = 0
        self.stored_acc = 0.0

    def _is_on(self, a):
        return self.online.get(a.aid, True)

    def _serves(self, a):
        """Can peers read from this node right now? (Overridden in
        onoff_return.py, where a returning node is shunned for a while.)"""
        return self._is_on(a)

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
                a.intent_at = -1                    # abandon pending work
                if a.sync_until >= 0:
                    a.sync_until = a.sync_target = -1
                self.gint.pop(a.aid, None)
            elif not on and r[a.aid] < self.p_on:
                self.online[a.aid] = True

    def step(self):
        if self.t == 0:                             # start in equilibrium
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
            on_cov = np.zeros(S, np.int16); all_cov = np.zeros(S, np.int16)
            for a in self.agents:
                if a.alive:
                    s, e = block(a.home, a.level, self.cfg.log2s)
                    all_cov[s:e] += 1
                    if self._serves(a):
                        on_cov[s:e] += 1
            u = int((on_cov == 0).sum())
            self.unavail += u
            self.bad += u > 0
            self.lost += int((all_cov == 0).sum())
            self.stored_acc += float(all_cov.sum())
            self.obs += 1


def run(args):
    scen, rule, R, f, off, forget, seed = args
    cfg = replace(Config(seed=seed), redundancy=R)
    ini, ev, jo = make_world(cfg, TICKS, **SCEN[scen])
    sim = OnOff(cfg, V7ARM if rule == "V7" else ALONG, ev, ini, jo, f, off, forget)
    m = sim.run(TICKS)
    S = cfg.sectors
    return {"scen": scen, "rule": rule, "R": R, "f": f, "off": off,
            "forget": forget, "seed": seed,
            "unavail": sim.unavail / (sim.obs * S), "bad": sim.bad / sim.obs,
            "lost": sim.lost, "stored": sim.stored_acc / sim.obs,
            "sync": int(m.cum_sync[-1])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=12)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    work = [(s, r, R, f, o, fg, SEED_BASE + i) for s in SCEN for r, R in RULES
            for f in FRACS for o in OFFS for fg in FORGETS for i in range(a.seeds)]
    rows, done = [], set()
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            if line.strip():
                x = json.loads(line); rows.append(x)
                done.add((x["scen"], x["rule"], x["R"], x["f"], x["off"],
                          x["forget"], x["seed"]))
    todo = [w for w in work if w not in done]
    print(f"{len(work)} runs ({len(todo)} to run)", flush=True)
    with open(OUT, "a", encoding="utf-8") as fh, Pool(a.procs) as pool:
        for i, x in enumerate(pool.imap_unordered(run, todo), 1):
            fh.write(json.dumps(x) + "\n"); fh.flush(); rows.append(x)
            if i % 100 == 0:
                print(f"  {i}/{len(todo)}", flush=True)
    summarise(rows, a.seeds)


def summarise(rows, seeds):
    L = ["# Offline-and-back nodes: what a user would feel", "",
         f"{seeds} seeds (from {SEED_BASE}), N = 200, {TICKS} ticks, measured from "
         f"t = {WARM}. online = long-run share of time a node is online; offline "
         "spell = mean ticks per absence (gossip lag is 8-24 ticks); forget = "
         "ticks before peers stop counting an absent node. 'unavailable' = chance "
         "a given record has no online holder at a random moment; 'bad ticks' = "
         "share of moments at which at least one record is unreachable; 'lost' = "
         "sector-ticks with no live holder at all (summed over runs).", ""]
    for s in SCEN:
        L += [f"## {s}", "",
              "| online | offline spell | forget | rule | R | unavailable | bad ticks | "
              "lost | stored | re-fetch |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for f in FRACS:
            for o in OFFS:
                for fg in FORGETS:
                    for r, R in RULES:
                        c = [x for x in rows if (x["scen"], x["rule"], x["R"], x["f"],
                             x["off"], x["forget"]) == (s, r, R, f, o, fg)]
                        if not c:
                            continue
                        mu = lambda k: float(np.mean([x[k] for x in c]))
                        L.append(f"| {f:.0%} | {o} | {'never' if fg == NEVER else fg} | "
                                 f"{r} | {R} | {100*mu('unavail'):.3f}% | "
                                 f"{100*mu('bad'):.1f}% | {sum(x['lost'] for x in c):,} | "
                                 f"{mu('stored'):,.0f} | {mu('sync'):,.0f} |")
        L.append("")
    md = os.path.join(RESULTS_DIR, "onoff_summary.md")
    open(md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
