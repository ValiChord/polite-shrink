"""
pileup_log — why does the default rule sometimes pile the ring onto a few
agents? (docs/cross_field_scan/WIDE_SUMMARY.md, U1). Five rival
explanations from the all-science search, each tested on one logged run:

  1 runaway growth (physics): big blocks more likely to grow
  2 most-probable size law (chemistry): final shares ~ geometric on the
    doubling ladder
  3 neutral drift (biology): P(grow) independent of size and history; the
    pile-up is luck, more growth events -> more luck
  4 reinforcement (social insects): having grown predicts growing again,
    at the same size
  5 self-excitation (earthquakes, Hawkes): a grow triggers nearby grows soon
    after

Calm world ("activation": no deaths), N = 200, R = 5, ticks 0..1499,
V6+alongside (the kitsune2 default) and V7, 20 seeds each. Logged without
touching the rules: each tick, every agent's level and whether it started a
grow (sync_target set this tick), at its decision epochs.

Follow-up (same file): the logs showed none of the five; the default's
shrink tie-break (lower id goes first) leaves high ids big. `--rotate P`
adds both rules again with the order reshuffled every P ticks
(Sim._outranks), and every table reports the rank correlation of final
size with agent id.

Usage: python sim/pileup_log.py [--seeds N] [--procs P] [--rotate P]
Output: results/pileup_log.md, results/pileup_log.jsonl
"""
from __future__ import annotations
import argparse, json, os
from multiprocessing import Pool
import numpy as np
from scipy.stats import spearmanr
from polite_shrink import Config, make_world, block
from fly_vs_v7 import build, RESULTS_DIR
from v6_study import SCEN_A, SEED_BASE

TICKS = 1500
W = 60          # "soon after" window for self-excitation, ticks (10 epochs)
RULES = ("V6+alongside", "V7")
ROTATE = 0      # set from --rotate; rules named "<rule> rot<P>" use it


def top_share(sizes, frac=0.1):
    s = np.sort(np.asarray(sizes))[::-1]
    k = max(1, int(np.ceil(frac * len(s))))
    return float(s[:k].sum() / max(1, s.sum()))


def run(args):
    rule, seed = args
    base, _, rot = rule.partition(" rot")
    cfg = Config(seed=seed)
    ini, ev, jo = make_world(cfg, TICKS, **SCEN_A["activation"])
    sim = build(base, cfg, ev, ini, jo)
    sim.rank_period = int(rot) if rot else 0
    L = cfg.log2s
    ex = []                          # decision epochs: (t, aid, level, grown before)
    gr = []                          # grow starts: (t, aid, level, grown before)
    events = []                      # (t, aid, level, start, end of new block)
    grown_before = set()
    prev_target = {}
    for t in range(TICKS):
        # exposure: agents at a decision epoch this tick (before the step)
        due = [a for a in sim.agents
               if a.alive and a.sync_until < 0 and t % cfg.eval_every == a.phase
               and (a.intent_at < 0 or not sim.v.polite)]
        for a in due:
            ex.append((t, a.aid, a.level, a.aid in grown_before))
        lv = {a.aid: a.level for a in sim.agents}
        sim.step()
        for a in sim.agents:
            if a.sync_target >= 0 and prev_target.get(a.aid, -1) < 0 and a.sync_target > lv.get(a.aid, -1) >= 0:
                l0 = lv[a.aid]
                gr.append((t, a.aid, l0, a.aid in grown_before))
                s, e = block(a.home, a.sync_target, L)
                events.append((t, a.aid, l0, s, e))
                grown_before.add(a.aid)
            prev_target[a.aid] = a.sync_target
    sizes = [1 << a.level for a in sim.agents if a.alive]
    ids = [a.aid for a in sim.agents if a.alive]
    id_rho = float(spearmanr(ids, sizes)[0]) if np.std(sizes) > 0 else 0.0
    # Classes, counted only from the first grow in the run (before that,
    # nobody grows: the opening shrink): 0 = never grows in the run,
    # 1 = will grow but has not yet (includes its first grow),
    # 2 = has grown before. Fixed traits (location) predict 1 ~ 2 > 0;
    # habit predicts 2 > 1.
    T0 = gr[0][0] if gr else TICKS
    ever = {x[1] for x in gr}
    cls = lambda aid, h: 2 if h else (1 if aid in ever else 0)
    expo = np.zeros((L + 1, 3)); grows = np.zeros((L + 1, 3))
    for t, aid, l, h in ex:
        if t >= T0:
            expo[l, cls(aid, h)] += 1
    for t, aid, l, h in gr:
        grows[l, cls(aid, h)] += 1
    # self-excitation: fraction of grows within W ticks after an earlier grow
    # whose new block overlaps this one's; baseline = same with times shuffled
    rng = np.random.default_rng(seed)

    def excited(ev_):
        n = 0
        for i, (t, aid, _l, s, e) in enumerate(ev_):
            n += any(0 < t - t2 <= W and aid2 != aid and s < e2 and s2 < e
                     for (t2, aid2, _l2, s2, e2) in ev_)
        return n / max(1, len(ev_))
    exc = excited(events)
    ts = np.array([x[0] for x in events])
    base = []
    for _ in range(5):
        sh = rng.permutation(ts) if len(ts) else ts
        base.append(excited([(int(sh[i]),) + tuple(events[i][1:]) for i in range(len(events))]))
    return dict(rule=rule, seed=seed, n_grows=len(events), top10=top_share(sizes),
                median=float(np.median(sizes)), id_rho=id_rho, busiest=int(max(sizes)),
                stored=int(sum(sizes)), expo=expo.tolist(), grows=grows.tolist(),
                excited=exc, excited_base=float(np.mean(base)),
                grow_times=[int(x[0]) for x in events])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--procs", type=int, default=3)
    ap.add_argument("--rotate", type=int, default=0)
    ap.add_argument("--out", default="pileup_log")
    a = ap.parse_args()
    rules = RULES + tuple(f"{r} rot{a.rotate}" for r in RULES) if a.rotate else RULES
    out = os.path.join(RESULTS_DIR, a.out + ".jsonl")
    with Pool(a.procs) as pool:
        rows = pool.map(run, [(r, SEED_BASE + i) for r in rules for i in range(a.seeds)])
    with open(out, "w", encoding="utf-8") as fh:
        for x in rows:
            fh.write(json.dumps(x) + "\n")
    L = [f"# Pile-up log ({a.seeds} seeds per rule, N = 200, R = 5, calm world, "
         f"t < {TICKS})", ""]
    for r in rules:
        c = [x for x in rows if x["rule"] == r]
        top = np.array([x["top10"] for x in c]); ng = np.array([x["n_grows"] for x in c])
        L += [f"## {r}", "",
              f"- busiest 10% hold: mean {100*top.mean():.0f}%, range "
              f"{100*top.min():.0f}-{100*top.max():.0f}%; median agent "
              f"{np.median([x['median'] for x in c]):.0f} sectors; stored "
              f"{np.mean([x['stored'] for x in c]):,.0f}",
              f"- grows per run: mean {ng.mean():.0f}, range {ng.min()}-{ng.max()}",
              f"- final size vs agent id, rank correlation: mean "
              f"{np.mean([x['id_rho'] for x in c]):+.2f} (0 = id does not matter)",
              f"- (3) correlation, grows per run vs busiest-10% share: "
              f"{np.corrcoef(ng, top)[0,1]:+.2f}" if ng.std() > 0 and top.std() > 0 else
              "- (3) correlation: no variation",
              f"- (5) grows within {W} ticks after an overlapping grow: "
              f"{100*np.mean([x['excited'] for x in c]):.0f}% vs "
              f"{100*np.mean([x['excited_base'] for x in c]):.0f}% with times shuffled",
              "", "(1)/(4) P(grow) per decision epoch, by block size and history:", "",
              "(from the first grow in each run; 'never' = agents that never grow; "
              "'not yet' = before their first grow; 'again' = after it)", "",
              "| size | epochs never | epochs not yet | P not yet | epochs again | P again |",
              "|---|---|---|---|---|---|"]
        E = np.sum([x["expo"] for x in c], axis=0); G = np.sum([x["grows"] for x in c], axis=0)
        for lv in range(E.shape[0]):
            if E[lv].sum() < 50:
                continue
            p = [G[lv, h] / E[lv, h] if E[lv, h] else float("nan") for h in (0, 1, 2)]
            L.append(f"| {1 << lv} | {E[lv,0]:,.0f} | {E[lv,1]:,.0f} | {p[1]:.4f} | "
                     f"{E[lv,2]:,.0f} | {p[2]:.4f} |")
        L.append("")
    md = os.path.join(RESULTS_DIR, a.out + ".md")
    open(md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
