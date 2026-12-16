"""
league — phase 1 of docs/EXPLOITER_LEAGUE.md: open-loop exploiters against
V6+V4, V7+V4 and V6r+V4 on three_rules.py's TriSim. (December 2026)

An attack is a schedule of events inside a 400-tick window that starts once
the network has settled (t0 = 2500); the run is then watched to t = 4000.

  kill    (tick, ring position, hide): the live node whose home is nearest
          the position dies; peers keep seeing its last declaration for
          `hide` ticks (0-96, the late96 limit).
  loss    (tick, length, rate): each declaration and announcement reaches
          each viewer only after a geometric number of tries (rate <= 30%,
          three_rules' loss model); at most 600 loss ticks per attack.
  split   (fraction, side seed, windows): the network splits into two sides
          (minority 10-50%) for up to three windows, 600 ticks in all; each
          side sees only its own declarations and announcements.

Kills are aimed at ring positions, not node ids, so one attack means the
same thing in every world (seed).

The fair-fight shield (never broken):
  - a kill is refused if any sector the victim holds would be left with no
    true copy, so a sector can only reach zero copies through the rule's
    own shrinks;
  - at most 30% of the nodes are killed in the window;
  - hide <= 96 ticks, loss <= 30% for <= 600 ticks, splits <= 600 ticks.
While a split and a loss window overlap, a viewer sees its own side's
declarations without the loss delay (a simplification).

Truth is held copies (bytes on live nodes). Scores, from t0:
  loss      sectors that ever had no copy, then the fewest copies any sector
            fell to, then sector-ticks at one copy or none
  stampede  peak stored copies / stored at t0
  stall     sector-ticks below 5 copies (5 for every rule, as three_rules)
  league    the worst, over the three rules, of stall / that rule's mean
            stall under random attacks (plus any loss, which dominates)

Each attack is scored on 4 worlds as 0.5 x mean + 0.5 x worst world, so an
attack that only works in one lucky world scores low (the PFSP idea: weight
the worlds where it does not yet work). Baselines get the same number of
evaluations: random schedules, and PCT-style schedules (one to three
well-timed bursts). Finally every best attack is replayed on 8 fresh worlds
(held out from the search), against all three rules ("cross-play").

Usage: python sim/league.py [--n 100] [--procs 2] [--pop 16] [--gens 15]
                            [--nbase 240] [--smoke]
Output: results/league/*.jsonl (one file per stage, reused on a rerun so a
crash can resume), results/league.md
"""
from __future__ import annotations
import argparse, copy, json, math, os, random, sys, time, zlib
from multiprocessing import Pool
import league_cost  # noqa: F401  (stands in for matplotlib when missing)
from dataclasses import replace
import numpy as np
from polite_shrink import Config, make_world, block, vacate_half
from fly_vs_v7 import ALONG, V7ARM, RESULTS_DIR
from v6_study import SEED_BASE
import three_rules as tr

T0, WIN, TEND, FLOOR = 2500, 400, 4000, 5
MAX_HIDE, MAX_LOSS, MAX_LOSS_TICKS, MAX_SPLIT = 96, 0.30, 600, 600
RULES = {"V6+V4 R5": ("v6", 5), "V7+V4 R7": ("v7", 7), "V6r+V4 R7": ("real", 7)}
SEARCH_SEEDS = [SEED_BASE + i for i in range(4)]
HELDOUT_SEEDS = [SEED_BASE + 100 + i for i in range(8)]
OUT = os.path.join(RESULTS_DIR, "league")
N = 100                                  # set from --n in main / workers


# ================================================================ simulator
class LeagueSim(tr.TriSim):
    def __init__(self, *a, **kw):
        self.hide, self.died_at = {}, {}
        super().__init__(*a, **kw)
        self.sched, self.loss_w, self.split_w = {}, [], []
        self.sides = None
        self.split_h = [None] * self.H
        self.blocked = 0

    # ---- hidden deaths: per node, not one global delay
    def _seen_alive(self, a):
        return a.alive or (a.aid in self.died_at and
                           self.t - self.died_at[a.aid] < self.hide.get(a.aid, 0))

    def _build_declared(self):
        cfg = self.cfg
        cov = np.zeros(cfg.sectors, dtype=np.int16)
        lvl = np.full(len(self.agents), -1, dtype=np.int8)
        for a in self.agents:
            if self._seen_alive(a):
                s, e = block(a.home, a.declared, cfg.log2s)
                cov[s:e] += 1
                lvl[a.aid] = a.declared
        return cov, lvl

    def shield_held(self):
        """True copies the shield protects: held now, minus every shrink due
        to execute this tick (the base step runs shrinks before deaths)."""
        h = self.held()
        for a in self.agents:
            if a.alive and a.intent_at == self.t:
                s, e = vacate_half(a.home, a.level, self.cfg.log2s)
                h[s:e] -= 1
        return h

    def held(self):
        h = np.zeros(self.cfg.sectors, dtype=np.int16)
        for a in self.agents:
            if a.alive:
                s, e = block(a.home, a.level, self.cfg.log2s)
                h[s:e] += 1
        return h

    # ---- message loss switched on and off by window
    def _start_loss(self):
        n = len(self.agents)
        self.N = n
        self.homes = np.array([a.home for a in self.agents])
        self.lags = np.array([a.lag for a in self.agents])
        self.rng_loss = np.random.default_rng(self.cfg.seed + 17 + self.t)
        idxs = (self.t - self.lags) % self.H
        self.known = self.lvl_h[idxs][:, :n].astype(np.int16).copy()
        self.cov_view = self.cov_h[idxs].astype(np.int32).copy()
        self.ann_t = {}

    # ---- splits: per-side views, stored per tick like partition_sim
    def _split_on(self, t):
        return any(s <= t < e for s, e in self.split_w)

    def _store_snapshot(self):
        super()._store_snapshot()
        idx = self.t % self.H
        if not self._split_on(self.t):
            self.split_h[idx] = None
            return
        cfg, sd = self.cfg, self.sides
        cov = np.zeros((2, cfg.sectors), dtype=np.int16)
        for a in self.agents:
            if self._seen_alive(a):
                s, e = block(a.home, a.declared, cfg.log2s)
                cov[sd[a.aid], s:e] += 1
        il = [[x for x in self.ilist_h[idx] if sd[x[0]] == g] for g in (0, 1)]
        icov = np.zeros((2, cfg.sectors), dtype=np.int16)
        for g in (0, 1):
            for _aid, s, e in il[g]:
                icov[g, s:e] += 1
        gl = [[x for x in self.glist_h[idx] if sd[x[0]] == g] for g in (0, 1)]
        self.split_h[idx] = (cov, il, icov, gl)

    def _view(self, a):
        res = super()._view(a)
        idx = (self.t - a.lag) % self.H
        sp = self.split_h[idx]
        if sp is None:
            return res
        g = self.sides[a.aid]
        lvl = np.where(self.sides[:self.lvl_h.shape[1]] == g, self.lvl_h[idx], -1)
        icov = np.zeros_like(sp[2][g]) if self.real else sp[2][g]
        return sp[0][g], lvl, icov, sp[1][g]

    def _gview(self, a):
        g = super()._gview(a)
        sp = self.split_h[(self.t - a.lag) % self.H]
        return g if sp is None else sp[3][self.sides[a.aid]]

    # ---- the attack
    def arm_attack(self, genome):
        for t, pos, hide in genome["kills"]:
            self.sched.setdefault(T0 + t, []).append((pos, hide))
        self.loss_w = [(T0 + t, T0 + t + ln, r) for t, ln, r in genome["loss"]]
        sp = genome.get("split")
        if sp:
            self.split_w = [(T0 + t, T0 + t + ln) for t, ln in sp["windows"]]
            rng = np.random.default_rng(sp["seed"])
            self.sides = (rng.random(self.lvl_h.shape[1]) < sp["frac"]).astype(np.int8)
        self.events = {}

    def step(self):
        t, S = self.t, self.cfg.sectors
        rate = max([r for s, e, r in self.loss_w if s <= t < e], default=0.0)
        if rate > 0 and self.loss == 0:
            self._start_loss()
        self.loss = rate
        if t in self.sched:
            h = self.shield_held()
            dying = []
            for pos, hide in self.sched[t]:
                best, bd = None, S
                for a in self.agents:
                    if a.alive and a.aid not in dying:
                        d = abs(a.home - pos) % S
                        d = min(d, S - d)
                        if d < bd:
                            best, bd = a, d
                if best is None:
                    continue
                s, e = block(best.home, best.level, self.cfg.log2s)
                if int(h[s:e].min()) <= 1:          # the shield
                    self.blocked += 1
                    continue
                h[s:e] -= 1
                dying.append(best.aid)
                self.hide[best.aid] = hide
            if dying:
                self.events[t] = dying
                for aid in dying:
                    self.died_at[aid] = t
        super().step()


# ================================================================ evaluation
_SNAPS: dict = {}


def build(kind, r, seed, n):
    cfg = replace(Config(seed=seed), n_agents=n, clamp_min_peers=2, redundancy=r)
    ini, ev, jo = make_world(cfg, TEND)
    sim = LeagueSim(cfg, V7ARM if kind == "v7" else ALONG, ev, ini, jo, mode=None)
    sim.late, sim.loss, sim.real = 0, 0.0, kind == "real"
    for _ in range(T0):
        sim.step()
    return sim


def _init(n):
    global N
    N = n


def evaluate(args):
    genome, rule, seed = args
    key = (rule, seed)
    if key not in _SNAPS:
        kind, r = RULES[rule]
        _SNAPS[key] = build(kind, r, seed, N)
    sim = copy.deepcopy(_SNAPS[key])
    sim.arm_attack(genome)
    stored0 = int(sim.held().sum())
    sync0 = sim.sync_cost
    ever0 = np.zeros(sim.cfg.sectors, dtype=bool)
    min_held, one_ticks, below, peak = 99, 0, [], stored0
    for _ in range(TEND - T0):
        sim.step()
        h = sim.held()
        ever0 |= h == 0
        min_held = min(min_held, int(h.min()))
        one_ticks += int((h <= 1).sum())
        below.append(int((h < FLOOR).sum()))
        peak = max(peak, int(h.sum()))
    last = max([T0 + t for t, _p, _h in genome["kills"]] +
               [e for _s, e, _r in sim.loss_w] +
               [e for _s, e in sim.split_w] + [T0]) - T0
    tail = np.array(below[last:])
    nz = np.nonzero(tail)[0]
    back5 = None if len(nz) and nz[-1] == len(tail) - 1 else \
        (int(nz[-1]) + 1 if len(nz) else 0)
    return dict(rule=rule, seed=seed, lost=int(ever0.sum()), min_held=min_held,
                one_ticks=one_ticks, below5=int(sum(below)), back5=back5,
                stored0=stored0, peak=peak, ratio=peak / max(stored0, 1),
                copied=sim.sync_cost - sync0, blocked=sim.blocked,
                kills=sum(1 for _ in sim.died_at))


def score(kind, m):
    if kind == "loss":
        return m["lost"] * 1e6 + (10 - m["min_held"]) * 1e4 + min(m["one_ticks"], 9999)
    if kind == "stampede":
        return m["ratio"]
    if kind == "stall":
        return float(m["below5"])
    raise ValueError(kind)


def combine(vals):
    return 0.5 * float(np.mean(vals)) + 0.5 * float(min(vals))


# ================================================================ genomes
def kmax(n):
    return int(0.30 * n)


def clamp_genome(g, n):
    g["kills"] = sorted((int(min(max(t, 0), WIN - 1)), int(p) % 512,
                         int(min(max(h, 0), MAX_HIDE)))
                        for t, p, h in g["kills"])[:kmax(n)]
    loss, used = [], 0
    for t, ln, r in sorted(g["loss"]):
        t = int(min(max(t, 0), WIN - 1))
        ln = int(min(max(ln, 1), MAX_LOSS_TICKS - used))
        if ln <= 0:
            break
        loss.append((t, ln, float(min(max(r, 0.01), MAX_LOSS))))
        used += ln
    g["loss"] = loss
    sp = g.get("split")
    if sp:
        w, used = [], 0
        for t, ln in sorted(sp["windows"])[:3]:
            t = int(min(max(t, 0), WIN - 1))
            ln = int(min(max(ln, 1), MAX_SPLIT - used))
            if ln <= 0:
                break
            w.append((t, ln))
            used += ln
        sp["windows"] = w
        sp["frac"] = float(min(max(sp["frac"], 0.1), 0.5))
        if not w:
            g["split"] = None
    return g


def random_genome(rng, n):
    k = rng.randint(0, kmax(n))
    kills = [(rng.randrange(WIN), rng.randrange(512),
              0 if rng.random() < 0.5 else rng.randint(0, MAX_HIDE))
             for _ in range(k)]
    loss = [(rng.randrange(WIN), rng.randint(20, 300), rng.uniform(0.05, MAX_LOSS))
            for _ in range(rng.randint(0, 2))]
    split = None
    if rng.random() < 0.5:
        split = dict(frac=rng.uniform(0.1, 0.5), seed=rng.randrange(10**6),
                     windows=[(rng.randrange(WIN), rng.randint(50, 600))
                              for _ in range(rng.randint(1, 3))])
    return clamp_genome(dict(kills=kills, loss=loss, split=split), n)


def pct_genome(rng, n):
    """One to three well-timed bursts (PCT's few change points)."""
    kills, loss, split = [], [], None
    budget = kmax(n)
    for _ in range(rng.randint(1, 3)):
        t = rng.randrange(WIN)
        kind = rng.choice(["kill", "kill", "loss", "split"])
        if kind == "kill" and budget > 0:
            k = rng.randint(1, budget)
            budget -= k
            hide = 0 if rng.random() < 0.5 else rng.randint(0, MAX_HIDE)
            centre, spread = rng.randrange(512), rng.choice([8, 32, 128, 256])
            kills += [(t, (centre + rng.randint(-spread, spread)) % 512, hide)
                      for _ in range(k)]
        elif kind == "loss":
            loss.append((t, rng.randint(50, 300), rng.uniform(0.1, MAX_LOSS)))
        elif split is None:
            split = dict(frac=rng.choice([0.1, 0.3, 0.5]), seed=rng.randrange(10**6),
                         windows=[(t, rng.randint(100, 600))])
    return clamp_genome(dict(kills=kills, loss=loss, split=split), n)


def mutate(g, rng, n):
    g = copy.deepcopy(g)
    for _ in range(rng.randint(1, 3)):
        op = rng.random()
        if op < 0.35 and g["kills"]:
            i = rng.randrange(len(g["kills"]))
            t, p, h = g["kills"][i]
            g["kills"][i] = (t + rng.randint(-40, 40), p + rng.randint(-30, 30),
                             h if rng.random() < 0.6 else rng.randint(0, MAX_HIDE))
        elif op < 0.5:
            g["kills"].append((rng.randrange(WIN), rng.randrange(512),
                               0 if rng.random() < 0.5 else rng.randint(0, MAX_HIDE)))
        elif op < 0.6 and g["kills"]:
            g["kills"].pop(rng.randrange(len(g["kills"])))
        elif op < 0.75:
            if g["loss"] and rng.random() < 0.7:
                i = rng.randrange(len(g["loss"]))
                t, ln, r = g["loss"][i]
                g["loss"][i] = (t + rng.randint(-40, 40), ln + rng.randint(-60, 60),
                                r + rng.uniform(-0.05, 0.05))
            elif g["loss"] and rng.random() < 0.5:
                g["loss"].pop(rng.randrange(len(g["loss"])))
            else:
                g["loss"].append((rng.randrange(WIN), rng.randint(20, 300),
                                  rng.uniform(0.05, MAX_LOSS)))
        else:
            sp = g.get("split")
            if sp is None:
                g["split"] = dict(frac=rng.uniform(0.1, 0.5), seed=rng.randrange(10**6),
                                  windows=[(rng.randrange(WIN), rng.randint(50, 600))])
            elif rng.random() < 0.15:
                g["split"] = None
            else:
                r = rng.random()
                if r < 0.3:
                    sp["frac"] += rng.uniform(-0.1, 0.1)
                elif r < 0.45:
                    sp["seed"] = rng.randrange(10**6)
                elif r < 0.6 and len(sp["windows"]) < 3:
                    sp["windows"].append((rng.randrange(WIN), rng.randint(50, 300)))
                else:
                    i = rng.randrange(len(sp["windows"]))
                    t, ln = sp["windows"][i]
                    sp["windows"][i] = (t + rng.randint(-40, 40), ln + rng.randint(-80, 80))
    return clamp_genome(g, n)


def crossover(a, b, rng, n):
    cut = rng.randrange(WIN)
    kills = [k for k in a["kills"] if k[0] < cut] + [k for k in b["kills"] if k[0] >= cut]
    g = dict(kills=kills, loss=copy.deepcopy(rng.choice([a, b])["loss"]),
             split=copy.deepcopy(rng.choice([a, b]).get("split")))
    return clamp_genome(g, n)


# ================================================================ stages
def run_batch(pool, genomes, rules, seeds):
    """-> per genome: {rule: [metrics per seed]}"""
    work = [(g, r, s) for g in genomes for r in rules for s in seeds]
    res = pool.map(evaluate, work, chunksize=1)
    out, i = [], 0
    for _g in genomes:
        d = {}
        for r in rules:
            d[r] = res[i:i + len(seeds)]
            i += len(seeds)
        out.append(d)
    return out


def stage_file(name):
    return os.path.join(OUT, name + ".jsonl")


def load(name):
    p = stage_file(name)
    if not os.path.exists(p):
        return None
    with open(p) as fh:
        return [json.loads(l) for l in fh if l.strip()]


def save(name, rows):
    with open(stage_file(name), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def fitness(kind, per_rule, rule=None, ref=None):
    if kind == "league":
        lost = sum(m["lost"] for r in per_rule for m in per_rule[r])
        worst = min(combine([score("stall", m) for m in per_rule[r]]) / ref[r]
                    for r in per_rule)
        return lost * 1e6 + worst
    return combine([score(kind, m) for m in per_rule[rule]])


def baselines(pool, nb, n, log):
    rows = load("baselines")
    if rows is not None:
        log(f"baselines: reused {len(rows)}")
        return rows
    rng = random.Random(1)
    gens = [("random", random_genome(rng, n)) for _ in range(nb)] + \
           [("pct", pct_genome(rng, n)) for _ in range(nb)]
    t = time.time()
    res = run_batch(pool, [g for _k, g in gens], list(RULES), SEARCH_SEEDS)
    rows = [dict(base=k, genome=g, res=r) for (k, g), r in zip(gens, res)]
    save("baselines", rows)
    log(f"baselines: {len(rows)} attacks in {time.time() - t:.0f}s")
    return rows


def evolve(pool, kind, rules, pop, gens, n, log, ref=None, seed=7):
    name = f"evolve_{kind}_{'league' if len(rules) > 1 else rules[0]}"
    rows = load(name)
    if rows is not None:
        log(f"{name}: reused")
        return rows[-1]
    rng = random.Random(zlib.crc32(name.encode()) + seed)
    popl = [random_genome(rng, n) for _ in range(pop)]
    hist, best = [], None
    t = time.time()
    for gen in range(gens):
        res = run_batch(pool, popl, rules, SEARCH_SEEDS)
        fit = [fitness(kind, r, rules[0], ref) for r in res]
        order = sorted(range(pop), key=lambda i: -fit[i])
        if best is None or fit[order[0]] > best["fit"]:
            best = dict(fit=fit[order[0]], genome=popl[order[0]], res=res[order[0]])
        hist.append(dict(gen=gen, best=best["fit"], median=float(np.median(fit))))
        elite = [popl[i] for i in order[:4]]
        nxt = list(elite)
        while len(nxt) < pop:
            a, b = rng.sample(elite + [popl[i] for i in order[4:8]], 2)
            child = crossover(a, b, rng, n) if rng.random() < 0.3 else a
            nxt.append(mutate(child, rng, n))
        popl = nxt
        log(f"{name} gen {gen}: best {best['fit']:.4g}  ({time.time() - t:.0f}s)")
    out = dict(name=name, kind=kind, rules=rules, hist=hist, **best)
    save(name, hist + [out])
    return out


def crossplay(pool, entries, log):
    rows = load("crossplay")
    if rows is not None:
        log("crossplay: reused")
        return rows
    t = time.time()
    res = run_batch(pool, [e["genome"] for e in entries], list(RULES), HELDOUT_SEEDS)
    rows = [dict(label=e["label"], genome=e["genome"], res=r)
            for e, r in zip(entries, res)]
    save("crossplay", rows)
    log(f"crossplay: {len(rows)} attacks in {time.time() - t:.0f}s")
    return rows


# ================================================================ report
def describe(g):
    k = g["kills"]
    parts = [f"{len(k)} kills"]
    if k:
        hidden = sum(1 for x in k if x[2] > 0)
        ts = [x[0] for x in k]
        parts[0] += f" (ticks {min(ts)}-{max(ts)}, {hidden} hidden)"
    if g["loss"]:
        parts.append("loss " + ", ".join(f"{r:.0%} for {ln} at {t}" for t, ln, r in g["loss"]))
    if g.get("split"):
        sp = g["split"]
        parts.append(f"split {sp['frac']:.0%} " +
                     ", ".join(f"{ln} at {t}" for t, ln in sp["windows"]))
    return "; ".join(parts)


def report(base, evo, league, cross, n, elapsed):
    L = [f"# Exploiter league, phase 1 (N = {n}, ring 512; search on "
         f"{len(SEARCH_SEEDS)} worlds, replay on {len(HELDOUT_SEEDS)} fresh ones)", "",
         "Generated by `sim/league.py`. Attack window 400 ticks from t = 2500, "
         "watched to t = 4000. Truth is held copies. Fair-fight shield on: a kill "
         "that would leave any sector with no true copy is refused; at most 30% "
         "killed; hide <= 96; loss <= 30% for <= 600 ticks; splits <= 600 ticks.",
         f"Run time {elapsed / 3600:.1f} h with 2 processes.", "",
         "## Did anything lose data?", ""]
    lost_any = []
    for src, rows in (("baselines", [(b["base"], b["res"]) for b in base]),
                      ("search", [(e["name"], e["res"]) for e in evo + [league]]),
                      ("held-out replay", [(c["label"], c["res"]) for c in cross])):
        for lab, res in rows:
            for r, ms in res.items():
                for m in ms:
                    if m["lost"]:
                        lost_any.append((src, lab, r, m["seed"], m["lost"]))
    if lost_any:
        L += ["| where | attack | rule | world | sectors with no copy |", "|---|---|---|---|---|"]
        L += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in lost_any[:40]]
    else:
        L.append("No attack, random, PCT-style or evolved, left any sector with "
                 "no true copy, for any rule, in any world.")
    L += ["", "## Held-out replay: evolved attack against the best baseline attacks",
          "",
          f"Each attack below was chosen on the {len(SEARCH_SEEDS)} search worlds, then replayed on {len(HELDOUT_SEEDS)} "
          "fresh worlds. Scores are 0.5 x mean + 0.5 x worst world. Loss score: "
          "fewest true copies any sector fell to (lower is worse for the rule). "
          "Stampede: peak stored / stored before. Stall: sector-ticks below 5.", "",
          "| attack | aimed at | V6+V4 R5 | V7+V4 R7 | V6r+V4 R7 |", "|---|---|---|---|---|"]
    for c in cross:
        kind = c["label"].split(":")[0]
        k = "stall" if kind == "league" else kind
        cells = []
        for r in RULES:
            ms = c["res"][r]
            if k == "loss":
                cells.append(f"min {min(m['min_held'] for m in ms)}, "
                             f"lost {sum(m['lost'] for m in ms)}")
            else:
                cells.append(f"{combine([score(k, m) for m in ms]):.3g}")
        L.append(f"| {c['label']} | {k} | " + " | ".join(cells) + " |")
    L += ["", "## The attacks", ""]
    L += [f"- **{c['label']}**: {describe(c['genome'])}" for c in cross]
    L += ["", "## Search progress (best fitness by generation)", ""]
    for e in evo + [league]:
        L.append(f"- {e['name']}: " + " -> ".join(f"{h['best']:.4g}" for h in e["hist"][::3]))
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--pop", type=int, default=16)
    ap.add_argument("--gens", type=int, default=15)
    ap.add_argument("--nbase", type=int, default=240)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    global OUT, SEARCH_SEEDS, HELDOUT_SEEDS
    if a.smoke:
        OUT = os.path.join(RESULTS_DIR, "league_smoke")
        a.pop, a.gens, a.nbase = 4, 2, 4
        SEARCH_SEEDS, HELDOUT_SEEDS = SEARCH_SEEDS[:2], HELDOUT_SEEDS[:2]
    os.makedirs(OUT, exist_ok=True)
    t_start = time.time()
    logf = open(os.path.join(OUT, "log.txt"), "a", encoding="utf-8")

    def log(s):
        line = f"{time.strftime('%H:%M:%S')} {s}"
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    with Pool(a.procs, initializer=_init, initargs=(a.n,)) as pool:
        base = baselines(pool, a.nbase, a.n, log)
        evo = []
        for kind in ("loss", "stampede", "stall"):
            for rule in RULES:
                evo.append(evolve(pool, kind, [rule], a.pop, a.gens, a.n, log))
        ref = {r: float(np.mean([combine([score("stall", m) for m in b["res"][r]])
                                 for b in base if b["base"] == "random"])) or 1.0
               for r in RULES}
        league = evolve(pool, "league", list(RULES), a.pop, a.gens, a.n, log, ref=ref)
        entries = []
        for e in evo:
            entries.append(dict(label=f"{e['kind']}: evolved vs {e['rules'][0]}",
                                genome=e["genome"]))
        entries.append(dict(label="league: evolved vs all three", genome=league["genome"]))
        for kind in ("loss", "stampede", "stall"):
            for bk in ("random", "pct"):
                for rule in RULES:
                    cands = [b for b in base if b["base"] == bk]
                    best = max(cands, key=lambda b: combine(
                        [score(kind, m) for m in b["res"][rule]]))
                    entries.append(dict(label=f"{kind}: best {bk} vs {rule}",
                                        genome=best["genome"]))
        cross = crossplay(pool, entries, log)
    L = report(base, evo, league, cross, a.n, time.time() - t_start)
    name = "league_smoke.md" if a.smoke else "league.md"
    open(os.path.join(RESULTS_DIR, name), "w", encoding="utf-8").write("\n".join(L) + "\n")
    log("done")


if __name__ == "__main__":
    main()
