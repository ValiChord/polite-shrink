# Cross-field scan: the problem with the networking words taken out

Purpose: look through every branch of mathematics for PROVEN results whose
mathematical form happens to fit one of these problems, whatever the field's
own subject is. The match is in the formula or structure, not the story
(Montgomery's prime-zero gaps matched Dyson's energy levels).

## F1. Covering under stale views (the core problem)

A circle is cut into S = 2^k cells. N players each have a home cell and hold
one aligned block containing it (size 1, 2, 4, ... cells). Rule: every cell
must be covered by at least R blocks. Each player may halve its block (keeping
the half with its home) or double it. Players act at their own times, on a
picture of everyone else that is up to L time steps old. Players can vanish
at any moment without warning. Goal: keep total block length small; never let
any cell reach 0 coverage; spend little time below R.
The hard part: two players who each see "R+1 copies, so I can leave" both
leave on the same stale picture, and coverage drops by 2.

## F2. Too many want to leave, nobody in charge

m identical players share a cell; at most j of them may leave. No leader, no
shared clock, messages delayed, players may vanish mid-decision. Every player
must eventually decide (no deadlock, no endless back-off), and never more
than j leave.

## F3. Mass loss

Given a layout (which players hold which cells) and a storage budget, a
random fraction q of players vanish at once, sometimes in correlated groups
(all players on one "provider"). Choose a layout that keeps the chance that
some cell loses ALL of its holders small. Only the minimal holder sets matter.

## F4. Flickering players and slow forgiveness

Each player is on, then off, then on again: a two-state Markov chain, mean
off-spell T, long-run on-fraction f. Observers notice an absence after delay
F, compensate by adding copies elsewhere, and only stop treating a returned
player as absent after a further delay D (5 to 20 times longer than T). The
compensation costs (copying, storage). Goal: availability (some on holder for
every cell) at low compensation cost, despite the slow forgiveness.

## F5. Many controllers, one delayed signal

Many independent controllers each react to the same aggregate (coverage),
seen with delay. Each reaction changes the aggregate for everyone. Result:
over-shoot and oscillation (all grow together, then all shrink together).
Want rules that converge without central coordination.

## Already known to us (do not return these)

Mutual exclusion and l-mutual inclusion (Kamei and Kakugawa), consensus,
leader election, Afek et al. 2011 fly MIS, copysets (Cidon 2013), TCP and
road-traffic congestion control (tested), set cover approximations,
consistent hashing and Chord, erasure codes, gossip protocols, CRDTs.
