"""
league2 — phase 2 of docs/EXPLOITER_LEAGUE.md: reactive (closed-loop)
exploiters. (December 2026)

Instead of a fixed schedule, the attacker watches the network during the
400-tick window and picks its victims as it goes. Every `period` ticks it
scores each live node with a small weighted sum of things an attacker could
plausibly see, and kills up to `per_step` of the top-scoring nodes whose
score is above `threshold`. Only the few weights are evolved, so the result
stays readable ("it learned to kill wide nodes while a neighbour is
mid-wait").

What the attacker sees, per live node (each scaled to about 0..1):
  width        how much of the ring it holds (level / 9)
  announcing   it has announced a shrink and is waiting to execute it
  growing      it is mid-grow (copying data in)
  thin         how close the thinnest sector it holds is to one copy:
               1 - (fewest true copies - 1) / R
  nbr_wait     share of the nodes overlapping it that are mid-wait
  nbr_grow     share of the nodes overlapping it that are mid-grow
  quiet        ticks since any node last announced a shrink (/ 100)

Each kill hides the death for `hide` ticks (0-96). Optional loss and split
windows are kept from phase 1's genome. The fair-fight shield, budget and
scoring are phase 1's (league.py): a kill that would leave a sector with no
true copy is refused; at most 30% killed.

Baselines are phase 1's random and PCT-style attacks (results/league/
baselines.jsonl); phase 1's best evolved schedules are replayed alongside.

Usage: python sim/league2.py [--n 100] [--procs 2] [--pop 16] [--gens 15]
                             [--smoke]
Output: results/league2/*.jsonl, results/league2.md
"""
from __future__ import annotations
import argparse, copy, json, os, random, time, zlib
from multiprocessing import Pool
import numpy as np
import league as L1
from polite_shrink import block

FEATS = ["width", "announcing", "growing", "thin", "nbr_wait", "nbr_grow", "quiet"]
OUT = os.path.join(L1.RESULTS_DIR, "league2")


class ReactiveSim(L1.LeagueSim):
    policy = None

    def arm_attack(self, genome):
        L1.LeagueSim.arm_attack(self, dict(kills=[], loss=genome["loss"],
                                           split=genome.get("split")))
        self.policy = genome["policy"]
        self.spent = 0
        self.last_ann = self.t
        self.budget = L1.kmax(len(self.agents))

    def _features(self, live, h):
        cfg, R = self.cfg, self.cfg.redundancy
        blocks = [block(a.home, a.level, cfg.log2s) for a in live]
        wait = np.zeros(cfg.sectors, dtype=np.int16)
        grow = np.zeros(cfg.sectors, dtype=np.int16)
        for a, (s, e) in zip(live, blocks):
            if a.intent_at >= 0:
                wait[s:e] += 1
            if a.sync_until >= 0:
                grow[s:e] += 1
        quiet = min((self.t - self.last_ann) / 100.0, 1.0)
        F = np.zeros((len(live), len(FEATS)))
        for i, (a, (s, e)) in enumerate(zip(live, blocks)):
            hold = h[s:e]
            F[i] = (a.level / cfg.log2s,
                    float(a.intent_at >= 0),
                    float(a.sync_until >= 0),
                    1.0 - (int(hold.min()) - 1) / R,
                    float(wait[s:e].max() - (a.intent_at >= 0)) / 3.0,
                    float(grow[s:e].max() - (a.sync_until >= 0)) / 3.0,
                    quiet)
        return np.clip(F, 0.0, 1.0)

    def step(self):
        t, p = self.t, self.policy
        if any(a.alive and a.intent_at >= 0 for a in self.agents):
            self.last_ann = t
        if (p is not None and L1.T0 <= t < L1.T0 + L1.WIN
                and (t - L1.T0) % p["period"] == 0 and self.spent < self.budget):
            live = [a for a in self.agents if a.alive]
            h = self.shield_held()
            sc = self._features(live, h) @ np.array(p["w"])
            dying = []
            for i in np.argsort(-sc):
                if sc[i] <= p["threshold"] or len(dying) >= p["per_step"] \
                        or self.spent >= self.budget:
                    break
                a = live[i]
                s, e = block(a.home, a.level, self.cfg.log2s)
                if int(h[s:e].min()) <= 1:          # the shield
                    self.blocked += 1
                    continue
                h[s:e] -= 1
                dying.append(a.aid)
                self.hide[a.aid] = p["hide"]
                self.spent += 1
            if dying:
                self.events[t] = dying
                for aid in dying:
                    self.died_at[aid] = t
        super().step()


def evaluate(args):
    genome, rule, seed = args
    key = (rule, seed)
    if key not in L1._SNAPS:
        kind, r = L1.RULES[rule]
        snap = L1.build(kind, r, seed, L1.N)
        snap.__class__ = ReactiveSim           # same state, reactive attacker
        L1._SNAPS[key] = snap
    sim = copy.deepcopy(L1._SNAPS[key])
    sim.arm_attack(genome)
    stored0 = int(sim.held().sum())
    sync0 = sim.sync_cost
    ever0 = np.zeros(sim.cfg.sectors, dtype=bool)
    min_held, one_ticks, below, peak = 99, 0, [], stored0
    for _ in range(L1.TEND - L1.T0):
        sim.step()
        h = sim.held()
        ever0 |= h == 0
        min_held = min(min_held, int(h.min()))
        one_ticks += int((h <= 1).sum())
        below.append(int((h < L1.FLOOR).sum()))
        peak = max(peak, int(h.sum()))
    kill_ts = list(sim.died_at.values())
    last = max(kill_ts + [e for _s, e, _r in sim.loss_w] +
               [e for _s, e in sim.split_w] + [L1.T0]) - L1.T0
    tail = np.array(below[last:])
    nz = np.nonzero(tail)[0]
    back5 = None if len(nz) and nz[-1] == len(tail) - 1 else \
        (int(nz[-1]) + 1 if len(nz) else 0)
    return dict(rule=rule, seed=seed, lost=int(ever0.sum()), min_held=min_held,
                one_ticks=one_ticks, below5=int(sum(below)), back5=back5,
                stored0=stored0, peak=peak, ratio=peak / max(stored0, 1),
                copied=sim.sync_cost - sync0, blocked=sim.blocked,
                kills=len(kill_ts))


# ------------------------------------------------------------- genomes
def random_policy(rng, n):
    g = L1.random_genome(rng, n)
    g["kills"] = []
    g["policy"] = dict(w=[rng.uniform(-1, 1) for _ in FEATS],
                       threshold=rng.uniform(-0.5, 1.0),
                       per_step=rng.randint(1, 6), period=rng.choice([1, 5, 10, 20, 40]),
                       hide=0 if rng.random() < 0.5 else rng.randint(0, L1.MAX_HIDE))
    return g


def mutate(g, rng, n):
    g = copy.deepcopy(g)
    p = g["policy"]
    for _ in range(rng.randint(1, 3)):
        r = rng.random()
        if r < 0.45:
            i = rng.randrange(len(FEATS))
            p["w"][i] = float(np.clip(p["w"][i] + rng.gauss(0, 0.3), -2, 2))
        elif r < 0.55:
            p["threshold"] += rng.gauss(0, 0.2)
        elif r < 0.62:
            p["per_step"] = int(np.clip(p["per_step"] + rng.choice([-1, 1]), 1, 10))
        elif r < 0.69:
            p["period"] = rng.choice([1, 5, 10, 20, 40])
        elif r < 0.78:
            p["hide"] = int(np.clip(p["hide"] + rng.randint(-30, 30), 0, L1.MAX_HIDE))
        else:                                   # loss / split parts, as phase 1
            h = L1.mutate(dict(kills=[], loss=g["loss"], split=g.get("split")), rng, n)
            g["loss"], g["split"] = h["loss"], h["split"]
    return g


def crossover(a, b, rng, n):
    g = copy.deepcopy(a)
    g["policy"]["w"] = [rng.choice([x, y]) for x, y in zip(a["policy"]["w"], b["policy"]["w"])]
    for k in ("threshold", "per_step", "period", "hide"):
        g["policy"][k] = rng.choice([a, b])["policy"][k]
    return g


def describe(g):
    p = g["policy"]
    w = sorted(zip(FEATS, p["w"]), key=lambda x: -abs(x[1]))
    s = ", ".join(f"{f} {v:+.2f}" for f, v in w[:4])
    out = (f"every {p['period']} ticks kill up to {p['per_step']} nodes scoring "
           f"> {p['threshold']:.2f}; weights {s}; hide {p['hide']}")
    if g["loss"]:
        out += "; loss " + ", ".join(f"{r:.0%} for {ln} at {t}" for t, ln, r in g["loss"])
    if g.get("split"):
        sp = g["split"]
        out += f"; split {sp['frac']:.0%} " + ", ".join(f"{ln} at {t}" for t, ln in sp["windows"])
    return out


# ------------------------------------------------------------- stages
def run_batch(pool, genomes, rules, seeds, fn=None):
    work = [(g, r, s) for g in genomes for r in rules for s in seeds]
    res = pool.map(fn or evaluate, work, chunksize=1)
    out, i = [], 0
    for _g in genomes:
        d = {}
        for r in rules:
            d[r] = res[i:i + len(seeds)]
            i += len(seeds)
        out.append(d)
    return out


def load(name):
    p = os.path.join(OUT, name + ".jsonl")
    if not os.path.exists(p):
        return None
    with open(p) as fh:
        return [json.loads(l) for l in fh if l.strip()]


def save(name, rows):
    with open(os.path.join(OUT, name + ".jsonl"), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def evolve(pool, kind, rules, pop, gens, n, log, ref=None):
    name = f"evolve_{kind}_{'league' if len(rules) > 1 else rules[0]}"
    rows = load(name)
    if rows is not None:
        log(f"{name}: reused")
        return rows[-1]
    rng = random.Random(zlib.crc32(name.encode()) + 11)
    popl = [random_policy(rng, n) for _ in range(pop)]
    hist, best, t = [], None, time.time()
    for gen in range(gens):
        res = run_batch(pool, popl, rules, L1.SEARCH_SEEDS)
        fit = [L1.fitness(kind, r, rules[0], ref) for r in res]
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--pop", type=int, default=16)
    ap.add_argument("--gens", type=int, default=15)
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    global OUT
    if a.smoke:
        OUT = os.path.join(L1.RESULTS_DIR, "league2_smoke")
        a.pop, a.gens = 4, 2
        L1.SEARCH_SEEDS, L1.HELDOUT_SEEDS = L1.SEARCH_SEEDS[:2], L1.HELDOUT_SEEDS[:2]
    os.makedirs(OUT, exist_ok=True)
    t_start = time.time()
    logf = open(os.path.join(OUT, "log.txt"), "a", encoding="utf-8")

    def log(s):
        line = f"{time.strftime('%H:%M:%S')} {s}"
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    base = L1.load("baselines")
    assert base, "run league.py first (needs results/league/baselines.jsonl)"
    p1 = {}
    for f in os.listdir(L1.OUT):
        if f.startswith("evolve_"):
            rows = L1.load(f[:-6])
            p1[rows[-1]["name"]] = rows[-1]
    ref = {r: float(np.mean([L1.combine([L1.score("stall", m) for m in b["res"][r]])
                             for b in base if b["base"] == "random"])) or 1.0
           for r in L1.RULES}
    with Pool(a.procs, initializer=L1._init, initargs=(a.n,)) as pool:
        evo = []
        for kind in ("loss", "stampede", "stall"):
            for rule in L1.RULES:
                evo.append(evolve(pool, kind, [rule], a.pop, a.gens, a.n, log))
        league = evolve(pool, "league", list(L1.RULES), a.pop, a.gens, a.n, log, ref=ref)
        cross = load("crossplay")
        if cross is None:
            t = time.time()
            genomes = [e["genome"] for e in evo + [league]]
            res = run_batch(pool, genomes, list(L1.RULES), L1.HELDOUT_SEEDS)
            cross = [dict(label=f"{e['kind']}: reactive vs "
                          f"{'all three' if len(e['rules']) > 1 else e['rules'][0]}",
                          genome=e["genome"], res=r) for e, r in zip(evo + [league], res)]
            save("crossplay", cross)
            log(f"crossplay: {len(cross)} in {time.time() - t:.0f}s")
    p1cross = {c["label"]: c for c in (L1.load("crossplay") or [])}
    Lines = report(evo, league, cross, p1cross, a.n, time.time() - t_start)
    name = "league2_smoke.md" if a.smoke else "league2.md"
    open(os.path.join(L1.RESULTS_DIR, name), "w", encoding="utf-8").write(
        "\n".join(Lines) + "\n")
    log("done")


def cell(kind, ms):
    if kind == "loss":
        return f"min {min(m['min_held'] for m in ms)}, lost {sum(m['lost'] for m in ms)}"
    return f"{L1.combine([L1.score(kind, m) for m in ms]):.3g}"


def report(evo, league, cross, p1cross, n, elapsed):
    R = list(L1.RULES)
    Ls = [f"# Exploiter league, phase 2: reactive attackers (N = {n}; search on "
          f"{len(L1.SEARCH_SEEDS)} worlds, replay on {len(L1.HELDOUT_SEEDS)} fresh ones)", "",
          "Generated by `sim/league2.py`. Same worlds, window, shield and scores as "
          "phase 1 (`results/league.md`). The attacker picks victims as it goes, "
          "from what it can see.", f"Run time {elapsed / 3600:.1f} h with 2 processes.", "",
          "## Did anything lose data?", ""]
    lost = [(c["label"], r, m["seed"], m["lost"]) for c in cross for r in R
            for m in c["res"][r] if m["lost"]]
    lost += [(e["name"] + " (search)", r, m["seed"], m["lost"]) for e in evo + [league]
             for r in e["res"] for m in e["res"][r] if m["lost"]]
    if lost:
        Ls += ["| attack | rule | world | sectors with no copy |", "|---|---|---|---|"]
        Ls += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in lost[:40]]
    else:
        Ls.append("No reactive attack left any sector with no true copy, for any rule, "
                  "in any world.")
    Ls += ["", "## Held-out replay: reactive against phase 1's best", "",
           "| attack | score | " + " | ".join(R) + " |", "|---|---|" + "---|" * len(R)]
    for c in cross:
        kind = c["label"].split(":")[0]
        k = "stall" if kind == "league" else kind
        Ls.append(f"| {c['label']} | {k} | " + " | ".join(cell(k, c["res"][r]) for r in R) + " |")
    for lab, c in p1cross.items():
        kind = lab.split(":")[0]
        k = "stall" if kind == "league" else kind
        Ls.append(f"| phase 1 {lab} | {k} | " + " | ".join(cell(k, c["res"][r]) for r in R) + " |")
    Ls += ["", "## What each reactive attacker learned", ""]
    Ls += [f"- **{c['label']}**: {describe(c['genome'])}" for c in cross]
    Ls += ["", "## Search progress", ""]
    Ls += [f"- {e['name']}: " + " -> ".join(f"{h['best']:.4g}" for h in e["hist"][::3])
           for e in evo + [league]]
    return Ls


if __name__ == "__main__":
    main()
