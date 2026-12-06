# Pile-up log (20 seeds per rule, N = 200, R = 5, calm world, t < 1500)

## V6+alongside

- busiest 10% hold: mean 90%, range 82-94%; median agent 1 sectors; stored 4,526
- grows per run: mean 248, range 48-417
- (3) correlation, grows per run vs busiest-10% share: -0.49
- (5) grows within 60 ticks after an overlapping grow: 77% vs 85% with times shuffled

(1)/(4) P(grow) per decision epoch, by block size and history:

(from the first grow in each run; 'never' = agents that never grow; 'not yet' = before their first grow; 'again' = after it)

| size | epochs never | epochs not yet | P not yet | epochs again | P again |
|---|---|---|---|---|---|
| 1 | 146,982 | 17,656 | 0.0263 | 34,198 | 0.0092 |
| 2 | 25,525 | 5,338 | 0.0227 | 15,557 | 0.0316 |
| 4 | 27,361 | 7,041 | 0.0254 | 16,137 | 0.0240 |
| 8 | 26,092 | 8,984 | 0.0317 | 17,595 | 0.0193 |
| 16 | 20,652 | 11,377 | 0.0358 | 18,646 | 0.0195 |
| 32 | 12,334 | 10,847 | 0.0380 | 16,808 | 0.0182 |
| 64 | 752 | 1,398 | 0.0494 | 13,835 | 0.0264 |
| 128 | 0 | 0 | nan | 7,975 | 0.0349 |
| 256 | 0 | 0 | nan | 5,970 | 0.0307 |
| 512 | 0 | 0 | nan | 9,259 | 0.0000 |

## V7

- busiest 10% hold: mean 33%, range 25-53%; median agent 8 sectors; stored 2,888
- grows per run: mean 4, range 0-11
- (3) correlation, grows per run vs busiest-10% share: +0.70
- (5) grows within 60 ticks after an overlapping grow: 18% vs 15% with times shuffled

(1)/(4) P(grow) per decision epoch, by block size and history:

(from the first grow in each run; 'never' = agents that never grow; 'not yet' = before their first grow; 'again' = after it)

| size | epochs never | epochs not yet | P not yet | epochs again | P again |
|---|---|---|---|---|---|
| 1 | 84,297 | 0 | nan | 92 | 0.0000 |
| 2 | 34,410 | 14 | 0.0714 | 19 | 0.0000 |
| 4 | 52,661 | 17 | 0.0588 | 146 | 0.0000 |
| 8 | 77,188 | 39 | 0.1538 | 175 | 0.0057 |
| 16 | 114,775 | 179 | 0.0782 | 540 | 0.0000 |
| 32 | 91,368 | 289 | 0.1211 | 1,656 | 0.0006 |
| 64 | 12,628 | 96 | 0.1458 | 4,704 | 0.0000 |
| 128 | 0 | 0 | nan | 1,201 | 0.0042 |
| 256 | 0 | 0 | nan | 472 | 0.0021 |
| 512 | 0 | 0 | nan | 105 | 0.0000 |

## Verdict on the five explanations (docs/cross_field_scan/WIDE_SUMMARY.md, U1)

- (4) habit: no. Agents grow at least as often before their first grow as after.
- (5) self-excitation: no. Fewer grows follow an overlapping grow than with times shuffled.
- (1) runaway: no clear sign. Per-epoch P(grow) changes little with size (growth ~ linear in size).
- (3) neutral drift: wrong sign in the simulator. More grows per run means LESS pile-up (-0.49), the opposite of the 50-node real runs.
- (2) size law: not tested directly; moot given the cause below.

What it is instead: NOT the tie-break (corrected 2026-12-05).

A first check (10 seeds) put final size vs agent id at +0.48 and blamed the
shrink tie-break (lower id goes first). That number was an artefact: most
agents end at one sector, and the quick rank method broke those ties in id
order. With ties averaged (scipy spearmanr), the id effect is +0.12, and
switching to an order reshuffled every 300 ticks (Sim._outranks,
rank_period; results/pileup_rotate.md) brings it to +0.01 while the
busiest 10% still hold 90% (range 84-95%), the same as before. So the
tie-break decides at most a little of WHO ends up big, not WHETHER the ring
piles up.

| V6+alongside, 10 seeds, ties averaged | id order fixed | reshuffled every 300 ticks |
|---|---|---|
| final size vs agent id | +0.12 | +0.01 |
| final size vs agent lag | +0.39 | +0.36 |
| busiest 10% hold (20 seeds) | 90% | 90% |

The strongest remaining lead is lag: slower agents stay bigger, whatever
the order. That fits a plain race (whoever shrinks last finds coverage
already at R and must stay), but it says who, not why the shares end so
uneven. V7 does not pile up (33-36%), with or without the reshuffle. U1 is
still unexplained in the simulator.

Real code: sharding_scale.rs now prints final sizes in id order (IDS line);
results in ../k2_scale_ids.log in the project folder.

Real code, 6 default runs (N 50, R 3; k2_scale_ids.log): final size vs id
order rho +0.19, +0.00, +0.03, -0.09, +0.07, +0.01. No id effect, matching
the corrected simulator result. Busiest 10%: 30, 40, 75, 36, 35, 41%; the
75% run has id rho +0.03.
