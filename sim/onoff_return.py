"""
onoff_return — the slow way back: kitsune2 keeps shunning a returning peer.

Reading kitsune2 (feat/sharding-v7b) and Holochain 0.7: a peer drops out of
coverage when it is marked unresponsive, and nothing ever clears that mark.
It lapses when the peer's agent info, as it stood when the mark was made,
expires. Agent infos are valid for 20 minutes and re-signed when under 5
remain, so the mark lapses 5-20 minutes after it is set. Until then peers
leave the returned node out of coverage and also do not gossip with, fetch
from or publish to it: its data is there but unused.

onoff_sim.py brings a returning node back at once. This adds the delay. A
node absent for at least FORGET ticks was marked at off_since + FORGET; the
mark lapses a uniform DELAY/4 .. DELAY ticks later. If the node is back
before then, peers neither count it nor read from it until the mark lapses;
it runs its own controller normally meanwhile. DELAY = 0 is onoff_sim.py's
model, and is also what clearing the mark on first contact would give.

Usage: python sim/onoff_return.py [--seeds N] [--procs P]
Output: results/onoff_return.md, results/onoff_return.jsonl
"""
from __future__ import annotations
import argparse
import json
import os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world
from fly_vs_v7 import V7ARM, ALONG, RESULTS_DIR
from onoff_sim import OnOff, SCEN, TICKS, WARM
from v6_study import SEED_BASE

OUT = os.path.join(RESULTS_DIR, "onoff_return.jsonl")
RULES = [("V6+alongside", 5), ("V7", 5), ("V7", 8)]
FRACS = (0.9, 0.7, 0.5)
OFFS = (60, 600)
FORGET = 48
DELAYS = (0, 200, 800)


class OnOffReturn(OnOff):
    def __init__(self, *a, delay, **k):
        self.delay = delay
        self.shun_until = {}
        super().__init__(*a, **k)
        self.drng = np.random.default_rng(self.cfg.seed + 2718)
        self.shunned_ticks = 0

    def _flip(self):
        was_off = {aid for aid, on in self.online.items() if not on}
        super()._flip()
        for aid in was_off:
            if self.online.get(aid, True):          # came back this tick
                marked = self.off_since[aid] + self.forget
                lapse = marked + (int(self.drng.uniform(self.delay / 4, self.delay))
                                  if self.delay else 0)
                if self.t >= marked and lapse > self.t:
                    self.shun_until[aid] = lapse

    def _shunned(self, a):
        return self.shun_until.get(a.aid, -1) > self.t

    def _visible(self, a):
        if self._is_on(a):
            return not self._shunned(a)
        return super()._visible(a)

    def _serves(self, a):
        return self._is_on(a) and not self._shunned(a)

    def step(self):
        super().step()
        if self.t - 1 >= WARM:
            self.shunned_ticks += sum(1 for a in self.agents
                                      if a.alive and self._is_on(a) and self._shunned(a))


def run(args):
    scen, rule, R, f, off, delay, seed = args
    cfg = replace(Config(seed=seed), redundancy=R)
    ini, ev, jo = make_world(cfg, TICKS, **SCEN[scen])
    sim = OnOffReturn(cfg, V7ARM if rule == "V7" else ALONG, ev, ini, jo, f, off,
                      FORGET, delay=delay)
    m = sim.run(TICKS)
    S = cfg.sectors
    return {"scen": scen, "rule": rule, "R": R, "f": f, "off": off, "delay": delay,
            "seed": seed, "unavail": sim.unavail / (sim.obs * S),
            "bad": sim.bad / sim.obs, "lost": sim.lost,
            "stored": sim.stored_acc / sim.obs, "sync": int(m.cum_sync[-1]),
            "shunned": sim.shunned_ticks / sim.obs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=8)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    work = [(s, r, R, f, o, d, SEED_BASE + i) for s in SCEN for r, R in RULES
            for f in FRACS for o in OFFS for d in DELAYS for i in range(a.seeds)]
    rows, done = [], set()
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            if line.strip():
                x = json.loads(line); rows.append(x)
                done.add((x["scen"], x["rule"], x["R"], x["f"], x["off"],
                          x["delay"], x["seed"]))
    todo = [w for w in work if w not in done]
    print(f"{len(work)} runs ({len(todo)} to run)", flush=True)
    with open(OUT, "a", encoding="utf-8") as fh, Pool(a.procs) as pool:
        for i, x in enumerate(pool.imap_unordered(run, todo), 1):
            fh.write(json.dumps(x) + "\n"); fh.flush(); rows.append(x)
            if i % 100 == 0:
                print(f"  {i}/{len(todo)}", flush=True)
    L = ["# The slow way back: returning peers shunned until their mark lapses", "",
         f"{a.seeds} seeds (from {SEED_BASE}), N = 200, {TICKS} ticks, measured from "
         f"t = {WARM}; peers notice an absence after {FORGET} ticks. delay = the "
         "longest a returned node stays shunned (uniform delay/4..delay after it "
         "was marked); 0 = accepted back at once (onoff_sim.py, or a "
         "clear-on-contact fix). 'shunned' = mean number of nodes online but "
         "ignored at any moment. Other columns as onoff_summary.md.", ""]
    for s in SCEN:
        L += [f"## {s}", "",
              "| online | offline spell | delay | rule | R | unavailable | bad ticks | "
              "shunned | stored | re-fetch |", "|---|---|---|---|---|---|---|---|---|---|"]
        for f in FRACS:
            for o in OFFS:
                for d in DELAYS:
                    for r, R in RULES:
                        c = [x for x in rows if (x["scen"], x["rule"], x["R"], x["f"],
                             x["off"], x["delay"]) == (s, r, R, f, o, d)]
                        if not c:
                            continue
                        mu = lambda k: float(np.mean([x[k] for x in c]))
                        L.append(f"| {f:.0%} | {o} | {d} | {r} | {R} | "
                                 f"{100*mu('unavail'):.3f}% | {100*mu('bad'):.1f}% | "
                                 f"{mu('shunned'):.1f} | {mu('stored'):,.0f} | "
                                 f"{mu('sync'):,.0f} |")
        L.append("")
    md = os.path.join(RESULTS_DIR, "onoff_return.md")
    open(md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
