"""
three_rules — V6+V4, V7+V4 and real-only growth (V6+V4 with announced
leavers NOT counted as gone when growing) side by side in the four
scenarios real-only had not faced: churn, late death detection, network
splits and lost messages. (December 2026)

Storage roughly matched, as in handover.py: V6+V4 at R = 5 (3,976-4,019
copies), V7+V4 and real-only at R = 7 (3,963-3,980 and 3,816-3,822).
N = 200, ring 512, clamp 2, run to 4000; events at t = 2500 unless noted.

Scenarios
  churn       deaths with p = 0.0004 per node per tick from t = 1200, joins
              at the same rate (v6_study's churn).
  late24/96   30% killed at t = 2500; peers keep seeing a dead node's last
              declaration for D ticks (D = 24, the largest gossip lag, and
              96, about twice the shrink wait). Truth (held copies) drops at
              once.
  split5050 / split9010   the network splits into two sides (50/50 or
              90/10) from 2500 to 3100, then heals; each side sees only its
              own declarations and announcements (partition_sim's model).
  flapping    three 150-tick 50/50 splits from 2500, 150-tick heals.
  loss10/30   30% killed at t = 2500; each declaration, and each announced
              shrink or grow, reaches each viewer only after a geometric
              number of tries (10% or 30% of messages lost; every lost
              message retried next tick). Joins: none in this scenario.

Measured from the event (t0) on, durability on held copies:
  loss (any sector with no copy), sector-ticks with no copy, sector-ticks
  below 5 copies, ticks until none below 5 after the last event, peak and
  final stored copies, copies made after t0, announcements and cancels;
  for splits, sector-ticks unreachable within a side during the split.

Usage: python sim/three_rules.py [--seeds N] [--procs P] [--scen a,b]
Output: results/three_rules.md, results/three_rules.jsonl
"""
from __future__ import annotations
import argparse, json, math, os
from dataclasses import replace
from multiprocessing import Pool
import numpy as np
from polite_shrink import Config, make_world, block
from fly_vs_v7 import ALONG, V7ARM, RESULTS_DIR
from repair_v7 import RepairMixin
from v6_study import SEED_BASE
from handover import HandoverSim
from partition_sim import make_sides, windows_group_of
from partition_v7 import PartitionV7Sim

N, FLOOR, T0, TICKS = 200, 5, 2500, 4000
RULES = {"V6+V4 R5": ("v6", 5), "V7+V4 R7": ("v7", 7),
         "real-only R7": ("real", 7), "V7r+V4 R7": ("v7r", 7)}
SCEN = {
    "churn": dict(world=dict(churn_from=1200, churn_death_p=0.0004), t0=1200),
    "late24": dict(world=dict(storm_at=T0, storm_frac=0.30), late=24),
    "late96": dict(world=dict(storm_at=T0, storm_frac=0.30), late=96),
    "split5050": dict(world={}, split=([(T0, T0 + 600)], 0.5)),
    "split9010": dict(world={}, split=([(T0, T0 + 600)], 0.1)),
    "flapping": dict(world={}, split=([(T0, T0 + 150), (T0 + 300, T0 + 450),
                                       (T0 + 600, T0 + 750)], 0.5)),
    "loss10": dict(world=dict(storm_at=T0, storm_frac=0.30), loss=0.10),
    "loss30": dict(world=dict(storm_at=T0, storm_frac=0.30), loss=0.30),
}


# ------------------------------------------------------------ real-only
class RealOnlyMixin:
    """Announced leavers do not count as gone for growing (icov is read
    only by growth and repair; the leaver's re-check uses ilist)."""
    real = False

    def _view(self, a):
        cov, lvl, icov, il = super()._view(a)
        if self.real:
            icov = np.zeros_like(icov)
        return cov, lvl, icov, il


# ---------------------------------------------------- late detection
class LateDeathMixin:
    late = 0

    def _build_declared(self):
        cfg = self.cfg
        cov = np.zeros(cfg.sectors, dtype=np.int16)
        lvl = np.full(len(self.agents), -1, dtype=np.int8)
        died = getattr(self, "died_at", {})
        for a in self.agents:
            if a.alive or (a.aid in died and self.t - died[a.aid] < self.late):
                s, e = block(a.home, a.declared, cfg.log2s)
                cov[s:e] += 1
                lvl[a.aid] = a.declared
        return cov, lvl

    def step(self):
        if not hasattr(self, "died_at"):
            self.died_at = {}
        for aid in self.events.get(self.t, ()):
            self.died_at[aid] = self.t
        super().step()
        if self.late:
            # held truth: only live nodes (the base reuses declared cov)
            held = np.zeros(self.cfg.sectors, dtype=np.int16)
            for a in self.agents:
                if a.alive:
                    s, e = block(a.home, a.level, self.cfg.log2s)
                    held[s:e] += 1
            self._last_held = held
            self.m.held_floor[-1] = int(held.min())
            self.m.held_zero[-1] = int((held == 0).sum())


# ------------------------------------------------------- lost messages
class LossMixin:
    """Each (viewer, peer) declaration is delivered with prob 1 - loss per
    tick (message_loss_sim's model, on any Sim). Announcements: viewer a
    sees an intent only after lag_a + k ticks, k ~ Geometric(1 - loss),
    fixed per (viewer, announcer, announce tick)."""
    loss = 0.0

    def _init_loss(self):
        n = len(self.agents)
        self.N = n
        self.homes = np.array([a.home for a in self.agents])
        self.lags = np.array([a.lag for a in self.agents])
        self.rng_loss = np.random.default_rng(self.cfg.seed + 17)
        self.known = np.tile(self.lvl_h[0, :n].astype(np.int16), (n, 1))
        self.cov_view = np.tile(self.cov_h[0].astype(np.int32), (n, 1))
        self.ann_t = {}

    def _extra(self, viewer, aid, t_ann):
        if self.loss <= 0:
            return 0
        u = (hash((viewer, aid, t_ann, self.cfg.seed)) % 10**9 + 0.5) / 10**9
        return int(math.floor(math.log(u) / math.log(self.loss)))

    def _deliver(self):
        n, cfg = self.N, self.cfg
        idxs = (self.t - self.lags) % self.H
        avail = self.lvl_h[idxs][:, :n].astype(np.int16)
        deliver = self.rng_loss.random((n, n)) >= self.loss
        deliver[np.arange(n), np.arange(n)] = True
        change = deliver & (avail != self.known)
        for a_i, p_i in zip(*np.where(change)):
            old, new = int(self.known[a_i, p_i]), int(avail[a_i, p_i])
            hp = int(self.homes[p_i])
            if old >= 0:
                s, e = block(hp, old, cfg.log2s)
                self.cov_view[a_i, s:e] -= 1
            if new >= 0:
                s, e = block(hp, new, cfg.log2s)
                self.cov_view[a_i, s:e] += 1
            self.known[a_i, p_i] = new

    def step(self):
        if self.loss > 0:
            assert not self.joins, "loss model is join-free"
            for a in self.agents:       # announce times of live intents
                if a.intent_at >= 0:
                    self.ann_t.setdefault(("s", a.aid), self.t)
                else:
                    self.ann_t.pop(("s", a.aid), None)
            for aid in list(getattr(self, "gint", {})):
                self.ann_t.setdefault(("g", aid), self.t)
            for k in [k for k in self.ann_t if k[0] == "g"
                      and k[1] not in self.gint]:
                del self.ann_t[k]
            self._deliver()
        super().step()

    def _seen(self, a, kind, lst):
        tv = self.t - a.lag
        out = []
        for item in lst:
            ta = self.ann_t.get((kind, item[0]))
            if item[0] == a.aid or ta is None or \
                    tv - ta >= self._extra(a.aid, (kind == "g", item[0]), ta):
                out.append(item)
        return out

    def _view(self, a):
        cov, lvl, icov, il = super()._view(a)
        if self.loss <= 0:
            return cov, lvl, icov, il
        il = self._seen(a, "s", il)
        icov = np.zeros(self.cfg.sectors, dtype=np.int16)
        for _aid, s, e in il:
            icov[s:e] += 1
        if getattr(self, "real", False):
            icov[:] = 0
        return self.cov_view[a.aid], self.known[a.aid], icov, il

    def _gview(self, a):
        g = super()._gview(a)
        return self._seen(a, "g", g) if self.loss > 0 else g


# ----------------------------------------------------------- the sims
class TriSim(LossMixin, LateDeathMixin, RealOnlyMixin, HandoverSim):
    pass


class SplitTri(RealOnlyMixin, RepairMixin, PartitionV7Sim):
    def __init__(self, cfg, arm, ev, ini, jo, group_of):
        super().__init__(cfg, arm, 10**6, ev, ini, jo, group_of)
        self.repair, self.repair_acc, self.repair_grows = True, {}, 0
        self._last_held = None

    def step(self):
        super().step()
        held = np.zeros(self.cfg.sectors, dtype=np.int16)
        for a in self.agents:
            if a.alive:
                s, e = block(a.home, a.level, self.cfg.log2s)
                held[s:e] += 1
        self._last_held = held


def run(args):
    scen, rule, seed = args
    sc = SCEN[scen]
    kind, r = RULES[rule]
    cfg = replace(Config(seed=seed), n_agents=N, clamp_min_peers=2,
                  redundancy=r)
    ini, ev, jo = make_world(cfg, TICKS, **sc["world"])
    arm = V7ARM if kind in ("v7", "v7r") else ALONG
    if "split" in sc:
        windows, frac = sc["split"]
        sides = make_sides(cfg, len(ini) + sum(len(j) for j in jo.values()),
                           frac)
        sim = SplitTri(cfg, arm, ev, ini, jo, windows_group_of(sides, windows))
        t_last = windows[-1][1]
    else:
        sim = TriSim(cfg, arm, ev, ini, jo, mode=None)
        sim.late = sc.get("late", 0)
        sim.loss = sc.get("loss", 0.0)
        if sim.loss:
            sim._init_loss()
        windows, t_last = None, sc.get("t0", T0)
    sim.real = kind in ("real", "v7r")
    t0 = sc.get("t0", T0)
    below, stored = [], []
    for t in range(TICKS):
        if t == t0 - 1:
            sync0, ann0, can0 = sim.sync_cost, sim.announces, sim.cancels
            pre = int(sum(1 << a.level for a in sim.agents if a.alive))
        sim.step()
        if t >= t0:
            below.append(int((sim._last_held < FLOOR).sum()))
            stored.append(int(sim._last_held.sum()))
    below = np.array(below)
    after_last = below[t_last - t0:]
    nz = np.nonzero(after_last)[0]
    back5 = None if len(nz) and nz[-1] == len(after_last) - 1 else \
        (int(nz[-1]) + 1 if len(nz) else 0)
    zero = np.array(sim.m.held_zero)[t0:]
    out = dict(scen=scen, rule=rule, seed=seed,
               loss=bool(zero.max() > 0), zero_ticks=int(zero.sum()),
               below5_ticks=int(below.sum()), back_to_5=back5,
               stored_t0=pre, stored_peak=max(stored),
               stored_end=stored[-1], copied_after=sim.sync_cost - sync0,
               announces=sim.announces - ann0, cancels=sim.cancels - can0)
    if windows:
        split_ticks = [t for s, e in windows for t in range(s, e)]
        out["unreachable_split"] = int(sum(sim.m.avail_zero[t]
                                           for t in split_ticks))
    return out


def table(rows, seeds):
    med = lambda v: float(np.median(v)) if v else float("nan")
    L = [f"# Three rules, four scenarios (N = {N}, ring 512, clamp 2; "
         f"{seeds} seeds per cell; same worlds for every rule)", "",
         "| scenario | rule | runs losing data | sector-ticks with no copy "
         "| sector-ticks below 5 | ticks until none below 5, after the "
         "last event (median; never) | stored before event / peak / end | "
         "copied after event | announces / cancels | unreachable in split |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for scen in SCEN:
        for rule in RULES:
            c = [x for x in rows if x["scen"] == scen and x["rule"] == rule]
            if not c:
                continue
            m = lambda f: np.mean([x[f] for x in c])
            b5 = [x["back_to_5"] for x in c if x["back_to_5"] is not None]
            never = sum(x["back_to_5"] is None for x in c)
            un = f"{m('unreachable_split'):,.0f}" if "unreachable_split" in c[0] else "-"
            L.append(f"| {scen} | {rule} | {sum(x['loss'] for x in c)}/{len(c)}"
                     f" | {m('zero_ticks'):,.1f} | {m('below5_ticks'):,.0f} | "
                     f"{med(b5):.0f}; {never} | {m('stored_t0'):,.0f} / "
                     f"{m('stored_peak'):,.0f} / {m('stored_end'):,.0f} | "
                     f"{m('copied_after'):,.0f} | {m('announces'):,.0f} / "
                     f"{m('cancels'):,.0f} | {un} |")
    L += ["", "Churn has no last event (deaths continue to the end): its "
          "'ticks until none below 5' is not meaningful. The message-loss "
          "model retries every tick, so 30% loss delays a message by under "
          "half a tick on average."]
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=48)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--scen", default=",".join(SCEN))
    ap.add_argument("--out", default="three_rules")
    ap.add_argument("--rules", default=",".join(RULES))
    ap.add_argument("--merge", default="",
                    help="comma-separated earlier .jsonl names to fold into the table")
    a = ap.parse_args()
    work = [(s, r, SEED_BASE + i) for i in range(a.seeds)
            for s in a.scen.split(",") for r in a.rules.split(",")]
    rows = []
    with Pool(a.procs) as p, open(os.path.join(RESULTS_DIR, a.out + ".jsonl"),
                                  "w") as fh:
        for x in p.imap_unordered(run, work):
            rows.append(x)
            fh.write(json.dumps(x) + "\n")
            fh.flush()
    for name in filter(None, a.merge.split(",")):
        with open(os.path.join(RESULTS_DIR, name + ".jsonl")) as fh:
            rows += [json.loads(l) for l in fh if l.strip()]
    L = table(rows, a.seeds)
    open(os.path.join(RESULTS_DIR, a.out + ".md"), "w",
         encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
