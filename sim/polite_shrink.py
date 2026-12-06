"""
polite_shrink — the two-phase "polite shrink" controller and its Stage-1
simulator for DHT storage-arc dynamics (kitsune2 issue #160).

This is the core contribution. The pattern is a few dozen lines: `_decide`
(phase 1 — announce a vacate intent instead of dropping) and
`_execute_intent` (phase 2 — re-check after waiting out staleness).

The RECOMMENDED rule is the `V6` variant ("patient lowest", October 2026):
count every racing intender as gone; if that fails only because of higher-id
racers, the lowest racer waits instead of cancelling; nobody announces while a
lower id is racing them. `V3` (the original lowest-id tie-break) and `V5` (the
AgentInfo encoding) are kept because every earlier study measures them; both
have a gap V6 closes — see REPORT_stale_views.md. The V4 expanding-ring repair extension subclasses `Sim` in
`repair_sim.py`. Everything else in the repo is a study built on this file.

(Renamed from `arc_sim.py`; no external reference pointed at the old name.)

Models N agents on a quantised ring of S sectors. Each agent claims an
*aligned power-of-two block* of sectors containing its fixed home sector
(faithful to kitsune's quantised-arc design: the only state is the block
"level"; level L = block of 2^L sectors; level log2(S) = full arc).

Every agent runs a local controller that decides, from a *stale* view of
peers' declared arcs (gossip lag), whether to grow (double) or shrink
(halve) its block to hold a redundancy target R. Four controller variants
isolate the ingredients under test:

  V0 naive        react immediately, synchronized epochs, instant drop
  V1 damped       + hysteresis scaled to the agent's own measured lag
                    (grow after 1x lag persistence, shrink after 4x)
  V2 +jitter      + desynchronised decision epochs (TCP-RED lesson)
  V3 polite       + two-phase shrink: announce intent, wait 2x max lag,
                    re-check, deterministic lowest-id-proceeds tie-break
                    (TCAS lesson); growers treat announced vacates as gone

Simplifications (documented in README.md): full peer visibility, one lag
per viewer (not per pair), honest agents, sync time linear in sectors,
no adversaries, no real network. This tests control-loop *dynamics* only.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

BIG = np.int32(2**31 - 1)


@dataclass
class Config:
    log2s: int = 9          # ring has S = 2^log2s sectors
    n_agents: int = 200
    redundancy: int = 5     # R: target copies of every sector
    lag_min: int = 8        # gossip staleness, ticks (per-viewer, fixed)
    lag_max: int = 24
    eval_every: int = 6     # decision-epoch period E, ticks
    sync_per_sector: float = 0.05   # ticks to fetch+validate one sector
    grow_k: float = 1.0     # grow-persistence  = grow_k  * own lag (ticks)
    shrink_k: float = 4.0   # shrink-persistence = shrink_k * own lag
    intent_delay: int = 50  # two-phase shrink wait (> 2 * lag_max)
    clamp_min_peers: int = 25   # V3: below this visible-peer count, go full
    seed: int = 42

    @property
    def sectors(self) -> int:
        return 1 << self.log2s


@dataclass
class Variant:
    name: str
    hysteresis: bool
    jitter: bool
    polite: bool
    agentinfo: bool = False     # carry the intent on the arc claim, not a message
    patient: bool = False       # V6: count every racer gone; lowest waits, not cancels


VARIANTS = [
    Variant("V0 naive", hysteresis=False, jitter=False, polite=False),
    Variant("V1 damped", hysteresis=True, jitter=False, polite=False),
    Variant("V2 damped+jitter", hysteresis=True, jitter=True, polite=False),
    Variant("V3 full (polite shrink)", hysteresis=True, jitter=True, polite=True),
    Variant("V5 polite (AgentInfo-only)", hysteresis=True, jitter=True,
            polite=True, agentinfo=True),
]

# V6 — polite shrink, "patient lowest". The recommended rule as of October 2026
# (REPORT_stale_views.md). Kept out of VARIANTS on purpose: several published
# studies iterate that list and their outputs would change if it grew.
#
#   COUNT    At the re-check, every intender racing me (announced, overlapping
#            my sectors) counts as already gone — V5's rule. Vacate if at least
#            R copies still remain. Nobody is ever counted as present while
#            announcing, so the safety proof for V5 applies unchanged: safe for
#            any number of nodes with a wait of at least the maximum lag,
#            provided deaths are noticed before anyone acts on a view that still
#            counts the dead node.
#   WAIT     If the count fails only because of HIGHER-id racers, and no lower
#            id is racing me, I am the lowest: keep my announcement up and
#            re-check next tick instead of cancelling.
#   YIELD    A node does not announce while it can see a lower-id intender
#            racing it for the same sectors.
#
# WAIT + YIELD are the TCAS ordering, used only to decide who goes next when
# the margin is thin: higher ids clear out of the way, the lowest goes through.
# That removes V5's weakness (identical nodes cancelling each other forever)
# without V3's (counting a higher-id racer as staying when it may be leaving —
# the gap a staggered cascade walks through). When the margin is wide the
# count passes for many nodes at once, so it shards concurrently.
#
# Like V3 it must SEE who is announcing — a dedicated message, or one explicit
# "intending to leave" bit on AgentInfo. A narrowed arc claim alone (V5) cannot
# tell an announcer from a node that has already left.
V6 = Variant("V6 polite shrink (patient lowest)", hysteresis=True, jitter=True,
             polite=True, patient=True)


@dataclass
class Agent:
    aid: int
    home: int
    lag: int
    phase: int
    level: int                  # block level actually HELD (synced, data present)
    alive: bool = True
    sync_until: int = -1        # tick when in-flight grow completes (-1 = none)
    sync_target: int = -1
    grow_acc: int = 0           # ticks the grow condition has persisted
    shrink_acc: int = 0
    intent_at: int = -1         # tick a pending vacate-intent executes (-1 = none)
    decl_level: int = -1        # block level DECLARED to peers; -1 = same as held
                                # (they differ only under the AgentInfo-only
                                # encoding, where announcing means publishing the
                                # reduced arc while still holding the data)

    @property
    def declared(self) -> int:
        return self.level if self.decl_level < 0 else self.decl_level


def block(home: int, level: int, log2s: int) -> tuple[int, int]:
    """Aligned block [start, end) of 2^level sectors containing `home`."""
    if level >= log2s:
        return 0, 1 << log2s
    size = 1 << level
    start = (home >> level) << level
    return start, start + size


def sibling_half(home: int, level: int, log2s: int) -> tuple[int, int]:
    """Sectors gained by growing level -> level+1 (the sibling half of the
    parent block). Contiguous by construction."""
    ps, pe = block(home, level + 1, log2s)
    cs, ce = block(home, level, log2s)
    return (ce, pe) if ps == cs else (ps, cs)


def vacate_half(home: int, level: int, log2s: int) -> tuple[int, int]:
    """Sectors dropped by shrinking level -> level-1 (the half of the current
    block not containing home)."""
    cs, ce = block(home, level, log2s)
    ks, ke = block(home, level - 1, log2s)
    return (ke, ce) if cs == ks else (cs, ks)


@dataclass
class Metrics:
    floor: list = field(default_factory=list)        # min DECLARED coverage
    frac_under: list = field(default_factory=list)   # fraction of sectors < R
    zero_sectors: list = field(default_factory=list) # sectors with 0 copies
    mean_level: list = field(default_factory=list)
    resizes: list = field(default_factory=list)      # arc changes this tick
    cum_sync: list = field(default_factory=list)     # cumulative sectors synced
    # Durability ground truth: bytes on disk, regardless of what is claimed.
    # Identical to the declared series above for every variant except the
    # AgentInfo-only one, where the gap between them is the cost of announcing
    # by un-declaring — reachable coverage dips while durability does not.
    held_floor: list = field(default_factory=list)
    held_zero: list = field(default_factory=list)


class Sim:
    # Class-level defaults, not just instance ones: `MixedSim` re-implements
    # __init__ without calling super() (deliberately, to keep its RNG draws
    # byte-identical), and still inherits _execute_intent, which counts here.
    announces = 0
    cancels = 0
    publishes = 0

    def __init__(self, cfg: Config, variant: Variant, events: dict,
                 initial: list[tuple[int, int]], joins: dict):
        """
        events:  tick -> list of agent ids that die at that tick
        initial: list of (home, lag) for the starting population
        joins:   tick -> list of (home, lag) joining at that tick
        (all pre-generated so every variant faces the identical world)
        """
        self.cfg = cfg
        self.v = variant
        self.events = events
        self.joins = joins
        self.t = 0
        self.m = Metrics()
        self.sync_cost = 0
        self.resize_events = 0
        self.announces = 0      # shrink intents raised
        self.cancels = 0        # intents that stood down at the re-check
        self.publishes = 0      # AgentInfo re-publishes the encoding costs

        S, H = cfg.sectors, cfg.lag_max + 2
        self.H = H
        max_agents = len(initial) + sum(len(j) for j in joins.values())
        self.agents: list[Agent] = []
        rng = np.random.default_rng(cfg.seed + 1)
        for home, lag in initial:
            phase = int(rng.integers(0, cfg.eval_every)) if variant.jitter else 0
            self.agents.append(Agent(len(self.agents), home, lag, phase,
                                     level=cfg.log2s))  # start full-arc
        self._join_rng = rng

        # Ring-buffer histories of the *declared* world, one slot per tick.
        self.cov_h = np.zeros((H, S), dtype=np.int16)
        self.lvl_h = np.full((H, max_agents), -1, dtype=np.int8)
        self.icov_h = np.zeros((H, S), dtype=np.int16)
        self.ilist_h: list[list[tuple[int, int, int]]] = [[] for _ in range(H)]
        snap_cov, snap_lvl = self._build_declared()
        for i in range(H):
            self.cov_h[i] = snap_cov
            self.lvl_h[i, :len(self.agents)] = snap_lvl

    @property
    def _agentinfo(self) -> bool:
        """True when this sim announces by narrowing its arc claim.

        Read through `getattr` because `MixedSim` (the rolling-upgrade,
        decoupled-clock and message-loss studies) carries a *per-agent*
        variant and deliberately never sets a sim-level `self.v`."""
        v = getattr(self, "v", None)
        return v is not None and v.agentinfo

    def _variant_for(self, a: Agent):
        """The deciding agent's variant: per-agent under MixedSim, else the sim's."""
        return getattr(a, "variant", None) or getattr(self, "v", None)

    def _yields(self, a: Agent, ilist) -> bool:
        """V6 YIELD: hold off announcing while a lower id is racing me."""
        v = self._variant_for(a)
        if v is None or not v.patient or a.level <= 0:
            return False
        vs, ve = vacate_half(a.home, a.level, self.cfg.log2s)
        return self._lower_racer(a, ilist, vs, ve)

    def _outranks(self, x: int, y: int) -> bool:
        """Tie-break order: does agent x go before agent y? Default: lower id
        first, as kitsune2 does. With `rank_period` > 0 (set on the sim), the
        order is reshuffled every `rank_period` ticks (a hash of id and
        round), so no agent is always last. Safety never reads the order
        (the patient re-check counts every racer as gone); it only decides
        who goes first. pileup_log.py, December 2026."""
        P = getattr(self, "rank_period", 0)
        if not P:
            return x < y
        r = self.t // P
        return (hash((x, r, self.cfg.seed)), x) < (hash((y, r, self.cfg.seed)), y)

    def _lower_racer(self, a: Agent, ilist, vs: int, ve: int) -> bool:
        """Is a lower-id (higher-ranked) intender racing me in [vs, ve)?"""
        return any(self._outranks(aid2, a.aid) and max(vs, s2) < min(ve, e2)
                   for aid2, s2, e2 in ilist)

    def _agentinfo_for(self, a: Agent) -> bool:
        """Per-agent form. `MixedSim` gives each agent its own variant, so a
        mixed population can run both encodings at once; the plain sim has one
        variant for everybody and falls back to it."""
        v = getattr(a, "variant", None)
        return v.agentinfo if v is not None else self._agentinfo

    # ---------------------------------------------------------- snapshots
    def _build_declared(self):
        """Coverage as PEERS see it — built from declared arcs. This is what
        decisions read, and what a reader can actually route to."""
        cfg = self.cfg
        cov = np.zeros(cfg.sectors, dtype=np.int16)
        lvl = np.full(len(self.agents), -1, dtype=np.int8)
        for a in self.agents:
            if a.alive:
                s, e = block(a.home, a.declared, cfg.log2s)
                cov[s:e] += 1
                lvl[a.aid] = a.declared
        return cov, lvl

    def _build_held(self):
        """Coverage of bytes actually on disk — the durability ground truth.
        Identical to declared for every variant except the AgentInfo-only one,
        where an announced-but-unexecuted node still holds what it no longer
        claims."""
        cfg = self.cfg
        cov = np.zeros(cfg.sectors, dtype=np.int16)
        for a in self.agents:
            if a.alive:
                s, e = block(a.home, a.level, cfg.log2s)
                cov[s:e] += 1
        return cov

    def _store_snapshot(self):
        cfg = self.cfg
        idx = self.t % self.H
        cov, lvl = self._build_declared()
        self.cov_h[idx] = cov
        self.lvl_h[idx, :len(self.agents)] = lvl
        icov = np.zeros(cfg.sectors, dtype=np.int16)
        ilist = []
        # Under the AgentInfo-only encoding there is no intent channel: an
        # announcer has already removed itself from the declared coverage above,
        # so both the grow-side subtraction (cov - icov) and the execute-side
        # tie-break degrade to reading `cov` alone. Leaving these empty *is* the
        # encoding — no other decision code needs to change.
        for a in self.agents:
            if (a.alive and a.intent_at > self.t
                    and not self._agentinfo_for(a)):
                s, e = vacate_half(a.home, a.level, cfg.log2s)
                icov[s:e] += 1
                ilist.append((a.aid, s, e))
        self.icov_h[idx] = icov
        self.ilist_h[idx] = ilist

    def _view(self, a: Agent):
        """The stale snapshots agent `a` sees at time t."""
        idx = (self.t - a.lag) % self.H
        return (self.cov_h[idx], self.lvl_h[idx],
                self.icov_h[idx], self.ilist_h[idx])

    # ---------------------------------------------------------- decisions
    def _sync_ticks(self, sectors_added: int) -> int:
        return max(1, round(self.cfg.sync_per_sector * sectors_added))

    def _start_grow(self, a: Agent):
        added = (1 << a.level) if a.level < self.cfg.log2s - 1 else \
                (self.cfg.sectors - (1 << a.level))
        a.sync_target = a.level + 1
        a.sync_until = self.t + self._sync_ticks(added)
        a.grow_acc = a.shrink_acc = 0
        if a.intent_at >= 0 and a.decl_level >= 0:
            a.decl_level = -1          # abort: re-publish the wider arc
            self.publishes += 1
        a.intent_at = -1
        self.sync_cost += added
        self.resize_events += 1

    def _do_shrink(self, a: Agent):
        a.level -= 1
        a.decl_level = -1              # declared and held coincide again
        a.grow_acc = a.shrink_acc = 0
        a.intent_at = -1
        self.resize_events += 1

    def _persistence_lag(self, a: Agent) -> float:
        """The lag hysteresis is scaled by: the agent's OWN measured lag.

        A hook rather than an inline `a.lag` so `oscillation_sweep.py` can test
        the alternative — one network-wide constant — which is what the
        decentralised delay-stability results (Johari & Tan 2001; Vinnicombe
        2002) say should be *less* stable when lags differ."""
        return a.lag

    def _decide(self, a: Agent):
        cfg = self.cfg
        cov, lvl, icov, _ilist = self._view(a)
        own_lvl_then = int(lvl[a.aid])  # my declaration as peers saw it then

        # V3 small-network clamp: too few visible peers -> full arc, always.
        if self.v.polite:
            visible = int((lvl[:len(self.agents)] >= 0).sum())
            if visible < cfg.clamp_min_peers:
                if a.level < cfg.log2s and a.sync_until < 0:
                    self._start_grow(a)
                return

        # Grow check: would the sibling half be under-covered?
        # (Polite variant treats announced vacates as already gone.)
        grow_cond = False
        if a.level < cfg.log2s:
            ws, we = sibling_half(a.home, a.level, cfg.log2s)
            eff = cov[ws:we] - icov[ws:we] if self.v.polite else cov[ws:we]
            grow_cond = bool(eff.min() < cfg.redundancy)

        # Shrink check: can the half I'd drop spare me?
        shrink_cond = False
        if a.level > 0:
            vs, ve = vacate_half(a.home, a.level, cfg.log2s)
            seg = cov[vs:ve].astype(np.int32)
            if own_lvl_then >= a.level:    # my old declaration covered it
                seg = seg - 1
            shrink_cond = bool(seg.min() >= cfg.redundancy + 1)

        # Hysteresis accumulators (in ticks; epochs advance them by E).
        E = cfg.eval_every
        a.grow_acc = a.grow_acc + E if grow_cond else 0
        a.shrink_acc = a.shrink_acc + E if shrink_cond else 0
        plag = self._persistence_lag(a)
        grow_need = math.ceil(cfg.grow_k * plag) if self.v.hysteresis else 0
        shrink_need = math.ceil(cfg.shrink_k * plag) if self.v.hysteresis else 0

        if grow_cond and a.grow_acc >= grow_need:
            self._start_grow(a)          # safety first: growing aborts intents
        elif (shrink_cond and a.shrink_acc >= shrink_need and a.intent_at < 0
              and not self._yields(a, _ilist)):
            if self.v.polite:
                a.intent_at = self.t + cfg.intent_delay
                self.announces += 1
                if self._agentinfo:
                    # Phase 1 IS the arc claim: publish the reduced arc now and
                    # keep serving the data until the gate clears.
                    a.decl_level = a.level - 1
                    self.publishes += 1
            else:
                self._do_shrink(a)

    def _execute_intent(self, a: Agent):
        """Two-phase shrink, phase 2: proceed only if the vacated half keeps
        >= R copies after me AND every lower-id (higher-priority) announced
        intender have all left (TCAS tie-break: lower id proceeds first;
        higher-id intenders count me the same way and so defer to me)."""
        cfg = self.cfg
        cov, lvl, _icov, ilist = self._view(a)
        vs, ve = vacate_half(a.home, a.level, cfg.log2s)
        eff = cov[vs:ve].astype(np.int32)
        if int(lvl[a.aid]) >= a.level:      # my own stale declaration covers it
            eff -= 1
        v = self._variant_for(a)
        if v is not None and v.patient:
            higher = False
            for aid2, s2, e2 in ilist:
                if aid2 == a.aid:
                    continue
                lo, hi = max(vs, s2), min(ve, e2)
                if lo < hi:
                    eff[lo - vs:hi - vs] -= 1   # every racer counts as gone
                    if self._outranks(a.aid, aid2):
                        higher = True
            go = bool(eff.min() >= cfg.redundancy)
            if (not go and higher
                    and not self._lower_racer(a, ilist, vs, ve)):
                a.intent_at = self.t + 1        # lowest racer: wait, don't cancel
                return
        else:
            for aid2, s2, e2 in ilist:
                if self._outranks(aid2, a.aid):  # only lower ids outrank me
                    lo, hi = max(vs, s2), min(ve, e2)
                    if lo < hi:
                        eff[lo - vs:hi - vs] -= 1
            go = bool(eff.min() >= cfg.redundancy)
        if go:
            self._do_shrink(a)
        else:
            a.intent_at = -1
            a.shrink_acc = 0
            self.cancels += 1
            if self._agentinfo_for(a) and a.decl_level >= 0:
                a.decl_level = -1      # stand down: re-publish the wider arc
                self.publishes += 1

    # ---------------------------------------------------------- main loop
    def step(self):
        cfg, t = self.cfg, self.t
        self.resize_events = 0

        # 1. Completed grows come online.
        for a in self.agents:
            if a.alive and 0 <= a.sync_until <= t:
                a.level = a.sync_target
                a.sync_until = a.sync_target = -1

        # 2. Due vacate-intents execute (polite variant only).
        for a in self.agents:
            if a.alive and a.intent_at == t:
                self._execute_intent(a)

        # 3. Decision epochs.
        for a in self.agents:
            if (a.alive and a.sync_until < 0
                    and t % cfg.eval_every == a.phase
                    and (a.intent_at < 0 or not self.v.polite)):
                self._decide(a)

        # 4. World events: deaths, joins.
        for aid in self.events.get(t, ()):
            self.agents[aid].alive = False
        for home, lag in self.joins.get(t, ()):
            phase = (int(self._join_rng.integers(0, cfg.eval_every))
                     if self.v.jitter else 0)
            a = Agent(len(self.agents), home, lag, phase, level=0)
            a.sync_until = t + 1   # tiny initial sync
            a.sync_target = 0
            self.agents.append(a)

        # 5. Publish declarations; 6. record ground truth.
        self._store_snapshot()
        cov = self.cov_h[t % self.H]
        alive_lv = [a.level for a in self.agents if a.alive]
        self.m.floor.append(int(cov.min()))
        self.m.frac_under.append(float((cov < cfg.redundancy).mean()))
        self.m.zero_sectors.append(int((cov == 0).sum()))
        self.m.mean_level.append(float(np.mean(alive_lv)) if alive_lv else 0.0)
        self.m.resizes.append(self.resize_events)
        self.m.cum_sync.append(self.sync_cost)
        held = (self._build_held()
                if self._agentinfo
                or any(a.decl_level >= 0 for a in self.agents)
                else cov)
        self._last_held = held      # per-sector, for subclasses that classify
        self.m.held_floor.append(int(held.min()))
        self.m.held_zero.append(int((held == 0).sum()))
        self.t += 1

    def run(self, ticks: int):
        for _ in range(ticks):
            self.step()
        return self.m


# ------------------------------------------------------------- scenarios
def make_world(cfg: Config, ticks: int, storm_at: int | None = None,
               storm_frac: float = 0.0, crowd_at: int | None = None,
               crowd_frac: float = 0.0, churn_from: int | None = None,
               churn_death_p: float = 0.0):
    """Pre-generate the identical world (homes, lags, deaths, joins) that
    every controller variant will face."""
    rng = np.random.default_rng(cfg.seed)
    S = cfg.sectors
    initial = [(int(rng.integers(0, S)),
                int(rng.integers(cfg.lag_min, cfg.lag_max + 1)))
               for _ in range(cfg.n_agents)]
    events: dict[int, list[int]] = {}
    joins: dict[int, list[tuple[int, int]]] = {}

    if storm_at is not None:
        victims = rng.choice(cfg.n_agents, int(cfg.n_agents * storm_frac),
                             replace=False)
        events[storm_at] = [int(v) for v in victims]

    if crowd_at is not None:
        joins[crowd_at] = [(int(rng.integers(0, S)),
                            int(rng.integers(cfg.lag_min, cfg.lag_max + 1)))
                           for _ in range(int(cfg.n_agents * crowd_frac))]

    if churn_from is not None:
        alive = set(range(cfg.n_agents))
        next_id = cfg.n_agents
        for t in range(churn_from, ticks):
            # sorted(): iterate in a defined order so the RNG-consumption
            # sequence is identical across interpreters (set order is not
            # a portability guarantee) — keeps results byte-reproducible.
            dead = [a for a in sorted(alive) if rng.random() < churn_death_p]
            if dead:
                events.setdefault(t, []).extend(dead)
                alive -= set(dead)
            n_join = rng.poisson(churn_death_p * cfg.n_agents)
            if n_join:
                js = [(int(rng.integers(0, S)),
                       int(rng.integers(cfg.lag_min, cfg.lag_max + 1)))
                      for _ in range(n_join)]
                joins.setdefault(t, []).extend(js)
                alive |= set(range(next_id, next_id + n_join))
                next_id += n_join
    return initial, events, joins
