# The tuning league: small, safe gains in copying and recovery

This adds a defending side to the [exploiter league](EXPLOITER_LEAGUE.md).
The exploiter league looks for ways to make the rules fail. The tuning
league looks for settings that make each rule a little cheaper or a little
faster. A change counts only if it never loses data and makes nothing
else worse.

Expect marginal gains: a few percent, not a new rule. The design is
built so that a small gain is real and not noise, and so that a
"no gain" result is still worth having.

## The idea in one paragraph

Each rule has a handful of dials: how long a node waits before shrinking,
how long a condition must hold before it acts, and how often it
re-checks. A search tries combinations of these dials in the simulator.
It scores every combination against every attack in the archive and on
networks it has never seen. It keeps a combination only if it **loses no
data anywhere** and is **no worse on any cost** than the current
settings. Then new attackers are trained against the improved settings,
and their best attacks join the archive. One round of tuning plus one
round of attacking makes one step of the arms race. The archive only
grows, so a step can never undo an earlier one.

## What "cheaper" and "faster" mean here

Four costs, all already measured by the simulator and by the Rust tests:

| Cost | What it measures | Why it matters |
|---|---|---|
| **Copies made** | sectors fetched across the network | bandwidth and load; the biggest gap between the rules so far |
| **Time below target** | sector-seconds below the target number of copies after a shock | the window in which a second failure could do damage |
| **Time back to target** | seconds until every sector is back at target | the same risk, seen as a deadline |
| **Peak storage** | the most stored at once, against the calm level | the cost of over-reacting |

**The target number of copies (5 or 6) is not a dial.** That number is set
mainly by how many nodes can die at once, not by the rule, and lowering
it trades safety for storage. The search may *report* the lowest target
at which a rule loses nothing under the archive, as information. It
never *proposes* a lower target.

## The hard rule, and the gate

A setting is accepted only if all of these hold:

1. **No data lost** on any archived attack, on any held-out network. There
   is no trade-off against this.
2. **No cost worse** than the current settings by more than the noise
   (measured as described below).
3. **At least one cost better** by more than the noise.

This is a *Pareto* gate: a gain on one measure cannot be bought with a
loss on another. It makes "only gains" true, but only for what has been
tested. Nothing guarantees gains against attacks nobody has found yet.

## Only dials that exist in the real code

A setting the Rust code cannot use is worthless. So the search only turns
dials that exist on both sides:

| Simulator | Rust fork (sharding config) |
|---|---|
| `intent_delay` (shrink wait) | `intent_wait` (a multiple of the measured gossip lag) and `intent_min_wait_ms` (its floor) |
| `shrink_k` (shrink persistence) | `shrink_persistence` |
| `grow_k` (grow persistence) | `grow_persistence` |
| `eval_every` (re-check period) | `check_interval_ms` |

Each gets 3 or 4 values around today's. V4's repair stagger (`repair_stagger`)
can be added later, once the first four are understood.

**The simulator must run with the recent-contact rule on** (`sim/recent.py`),
because the real code has it. Tuning without it would tune against a
weakness the real code does not have.

## Measuring the noise first

Before any search, run today's settings many times on different networks
and measure how much each cost varies from run to run. A gain counts only
if it is larger than about twice the standard error. Without this step,
the search will "find" gains that are luck, and marginal gains are
exactly the size that luck produces.

## The search

- **Start with a plain grid**, not a learner: 4 dials × 3 values = 81
  combinations per rule. That is small enough to run in full and to read
  by eye. Learned search (for example CMA-ES) only becomes worth it with
  more dials.
- **Screen at 100 nodes, confirm at 200.** At 100 nodes one evaluation takes
  about 1–1.5 s from a warmed snapshot; at 200, about 2.5–3 s.
- **Score each combination on**: every archived attack (phase 1, phase 2,
  the recent-contact replay, and the random-wait set), plus fresh
  networks held out from every earlier run.
- **Keep the Pareto front**, not a single winner. The front shows the real
  trade-offs, for example "less copying costs a little more time below
  target", which is useful even when nothing passes the gate.

## Attackers that hunt for waste

Two new exploiters join the league, scored on cost rather than loss:

| Exploiter | Scores | Aimed at |
|---|---|---|
| **Thrash** | copies made per node lost | settings that over-react, growing and shrinking and growing again |
| **Pile-up** | the busiest node's storage against the average | settings that load a few nodes, as V6+V4 does under churn |

They obey the same fair-fight limits as the other exploiters. Their best
attacks join the archive, so every later tuning round must pass them too.

## One round

1. Tune each rule against the archive (the grid above).
2. Train Loss, Stall, Thrash and Pile-up exploiters against the tuned
   settings.
3. Add their best attacks to the archive.
4. Re-check the tuned settings against the new archive. A setting that now
   fails drops out.

**Stop when a round finds no gain beyond the noise.** That is a result in
itself: it means these dials are used up, and any further gain needs a new
idea in the rule, the way V6r came from rethinking growth.

## From simulator to real code

The simulator and the Rust code have disagreed by a factor of three or so
(V6r+V4's stampede). So the best one or two settings per rule are rerun on
the Rust code before anything is believed: 5 churn seeds, the die-off and
the split. The gain must point the same way on the real code, and must
not lose data. Only then would a setting be proposed as a new default in
the fork.

## Cost on this PC

- Archive of about 40 attacks × 4 networks = about 160 evaluations per
  setting, about 3 minutes at 100 nodes with `--procs 2`.
- 81 settings × 3 rules: about 12 hours, so two overnight runs, or one if
  the grid is trimmed to 2 dials first.
- Confirmation at 200 nodes and on the real code: an extra day of runs.
- Always one job at a time: no Rust builds while it runs.

## What would count as a result

- **A gain:** a setting that passes the gate in simulation and shows the
  same direction on the real code. Expected size: a few percent on copying
  or recovery time.
- **A clean "no gain":** the grid finds nothing beyond noise. That says
  today's settings are already near the best these dials allow, which is
  worth knowing before anyone else spends time tuning them.
- **A big discovery** would look like one dial that matters far more than
  the others, or a Pareto front with a sharp corner. Either would point to
  where a new rule idea should go.
