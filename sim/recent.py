"""
recent — replay the league's attacks with the real code's recent-contact rule.

The Rust fork (K2ShardingConfig::require_recent_contact, default on since
October 2026) counts a holder for SHRINK decisions only if it was heard from
within the current wait. A dead node is last heard from when it dies, so it
stops counting for shrinks one wait after death, however long its death stays
undetected. Grow decisions still count every holder not known dead. The
simulator never had this rule; phase 1 and 2 losses all came from deaths
hidden for longer than the wait.

Model: in the shrink checks (announce and re-check), drop from the viewer's
coverage every holder that died at least `intent_delay` ticks ago, using the
level the viewer sees it at. Split sides already hide the other side. Message
loss is not modelled as silence (30% loss rarely silences a gossiping peer for
a whole wait), so the rule is if anything slightly weaker here than in Rust.

Baseline (without the rule) is jitter.py's "fixed 50" rows: same attacks, same
worlds, same PCT generator seed.

Usage: python sim/recent.py [--procs 2] [--npct 60]
Output: results/recent/*.jsonl, results/recent.md
"""
from __future__ import annotations
import argparse, copy, json, os, random, time
from multiprocessing import Pool
from dataclasses import replace
import numpy as np
import league as L1
import league2 as L2
import jitter as J
from polite_shrink import Config, make_world, block
from fly_vs_v7 import ALONG, V7ARM, RESULTS_DIR

OUT = os.path.join(RESULTS_DIR, "recent")


class RecentMixin:
    """Shrink decisions see only holders heard from within the wait."""
    _shrinking = False

    def _view(self, a):
        cov, lvl, icov, il = super()._view(a)
        if not self._shrinking:
            return cov, lvl, icov, il
        wait = self.cfg.intent_delay
        cov = cov.astype(np.int32).copy()
        for aid, td in self.died_at.items():
            if self.t - td >= wait and aid < len(lvl) and lvl[aid] >= 0:
                s, e = block(self.agents[aid].home, int(lvl[aid]), self.cfg.log2s)
                cov[s:e] -= 1
        return cov, lvl, icov, il

    def _execute_intent(self, a):
        self._shrinking = True
        try:
            super()._execute_intent(a)
        finally:
            self._shrinking = False

    def _decide(self, a):
        before = a.intent_at
        super()._decide(a)
        if a.intent_at < 0 or a.intent_at == before or self.cfg.intent_delay <= 0:
            return
        # A shrink was just announced on the full view; re-run the shrink test
        # on the recent-contact view and withdraw the announcement if it fails.
        self._shrinking = True
        try:
            cov, lvl, _ic, _il = self._view(a)
        finally:
            self._shrinking = False
        vs, ve = L1.vacate_half(a.home, a.level, self.cfg.log2s)
        seg = cov[vs:ve].astype(np.int32)
        if int(lvl[a.aid]) >= a.level:
            seg = seg - 1
        if not bool(seg.min() >= self.cfg.redundancy + 1):
            a.intent_at = -1
            a.shrink_acc = 0
            self.announces -= 1


class RLeague(RecentMixin, L1.LeagueSim):
    pass


class RReactive(RecentMixin, L2.ReactiveSim):
    pass


_SNAPS = {}


def build(rule, seed, n):
    kind, r = L1.RULES[rule]
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2, redundancy=r,
                  intent_delay=50)
    ini, ev, jo = make_world(cfg, L1.TEND)
    sim = RLeague(cfg, V7ARM if kind == "v7" else ALONG, ev, ini, jo, mode=None)
    sim.late, sim.loss, sim.real = 0, 0.0, kind == "real"
    for _ in range(L1.T0):
        sim.step()
    return sim


def evaluate(args):
    genome, rule, seed = args
    key = (rule, seed)
    if key not in _SNAPS:
        _SNAPS[key] = build(rule, seed, L1.N)
    sim = copy.deepcopy(_SNAPS[key])
    if "policy" in genome:
        sim.__class__ = RReactive
    sim.arm_attack(genome)
    stored0 = int(sim.held().sum())
    sync0 = sim.sync_cost
    ever0 = np.zeros(sim.cfg.sectors, dtype=bool)
    min_held, below, peak = 99, 0, stored0
    for _ in range(L1.TEND - L1.T0):
        sim.step()
        h = sim.held()
        ever0 |= h == 0
        min_held = min(min_held, int(h.min()))
        below += int((h < L1.FLOOR).sum())
        peak = max(peak, int(h.sum()))
    return dict(rule=rule, seed=seed, lost=int(ever0.sum()), min_held=min_held,
                below5=below, stored0=stored0, peak=peak, copied=sim.sync_cost - sync0)


def run(pool, label, attacks, seeds, log):
    path = os.path.join(OUT, f"{label}.jsonl")
    if os.path.exists(path):
        log(f"{label}: reused")
        return [json.loads(x) for x in open(path, encoding="utf-8")]
    jobs = [(g, r, s) for _n, g in attacks for r in L1.RULES for s in seeds]
    names = [n for n, _g in attacks for _r in L1.RULES for _s in seeds]
    t = time.time()
    res = pool.map(evaluate, jobs, chunksize=4)
    rows = [dict(attack=n, **m) for n, m in zip(names, res)]
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    log(f"{label}: {len(jobs)} runs in {time.time() - t:.0f}s")
    return rows


def _base(label):
    p = os.path.join(RESULTS_DIR, "jitter", f"{label}.jsonl")
    if not os.path.exists(p):
        return []
    return [m for m in (json.loads(x) for x in open(p, encoding="utf-8"))
            if m["variant"] == "fixed 50"]


def report(ra, rp, npct):
    L = ["# The league's attacks with the recent-contact rule", "",
         "Generated by `sim/recent.py`. 'Without' = today's simulator (jitter.py, "
         "fixed 50 wait); 'with' = shrink decisions count only holders heard from "
         "within the wait, as the Rust fork does by default. Same attacks, worlds "
         "and wait.", ""]
    for title, rows, base in (("Archived attacks, 8 held-out worlds", ra, _base("archived")),
                              (f"Fresh PCT-style attacks ({npct}), 4 search worlds", rp,
                               _base("pct"))):
        L += [f"## {title}", "",
              "| rule | rule set | runs losing data | sectors lost (total) | worst run | "
              "fewest copies | sector-ticks below 5 (mean) | stored at attack (mean) | "
              "peak (mean) | copied (mean) |", "|---|---|---|---|---|---|---|---|---|---|"]
        for rule in L1.RULES:
            for lab, src in (("without", base), ("with recent contact", rows)):
                ms = [m for m in src if m["rule"] == rule]
                if not ms:
                    continue
                L.append(f"| {rule} | {lab} | {sum(1 for m in ms if m['lost'])} of {len(ms)} | "
                         f"{sum(m['lost'] for m in ms)} | {max(m['lost'] for m in ms)} | "
                         f"{min(m['min_held'] for m in ms)} | "
                         f"{np.mean([m['below5'] for m in ms]):,.0f} | "
                         f"{np.mean([m['stored0'] for m in ms]):,.0f} | "
                         f"{np.mean([m['peak'] for m in ms]):,.0f} | "
                         f"{np.mean([m['copied'] for m in ms]):,.0f} |")
        L.append("")
    lost = [m for m in ra + rp if m["lost"]]
    L += ["## Runs that still lost data with the rule", ""]
    L += [f"- {m['attack']}, {m['rule']}, world {m['seed']}: {m['lost']} sectors"
          for m in lost] or ["None."]
    L.append("")
    open(os.path.join(RESULTS_DIR, "recent.md"), "w", encoding="utf-8").write("\n".join(L))


def _init(n):
    L1.N = n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--npct", type=int, default=60)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    global OUT
    if a.smoke:
        OUT = os.path.join(RESULTS_DIR, "recent_smoke")
    os.makedirs(OUT, exist_ok=True)
    L1.N = a.n
    logf = open(os.path.join(OUT, "log.txt"), "a", encoding="utf-8")

    def log(s):
        line = time.strftime("%H:%M:%S ") + s
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    arch = J.archived_attacks()
    rng = random.Random(20261215)          # same PCT attacks as jitter.py
    pct = [(f"pct #{i}", L1.pct_genome(rng, a.n)) for i in range(a.npct)]
    held, search = L1.HELDOUT_SEEDS, L1.SEARCH_SEEDS
    if a.smoke:
        arch, pct, held, search = arch[:2], pct[:1], held[:1], search[:1]
    log(f"{len(arch)} archived attacks, {len(pct)} PCT attacks, recent contact on")
    with Pool(a.procs, initializer=_init, initargs=(a.n,)) as pool:
        ra = run(pool, "archived", arch, held, log)
        rp = run(pool, "pct", pct, search, log)
    report(ra, rp, len(pct))
    log("done")


if __name__ == "__main__":
    main()
