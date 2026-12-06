# Wide search (all of science): summary, 2026-12-04

8 batches (sci_batch_1..8.md), one Sonnet helper at a time, brief in
wide_search_brief.md. Matched by problem shape (F1-F5) and by our
unexplained numbers (U1-U6). Citations marked verified/unverified in each
batch file; only Carbonite was re-checked by me against the primary page.

## Strongest: prior art for the slow-return problem (F4/U3)
Chun, Dabek, Haeberlen, Sit, Weatherspoon, Kaashoek, Kubiatowicz, Morris,
"Efficient Replica Maintenance for Distributed Storage Systems", NSDI 2006
(Carbonite). VERIFIED (usenix.org): "Reintegrating returning replicas is key
to avoiding unnecessary copying." Independent, published support for
kitsune2 clear-on-contact (fork commit 1a49c2e). Usable if the issue is ever
raised with Holochain (Ceri's call).
Supporting: Ceph waits 600 s before treating a node as out, with a
subtree limit and min-in-ratio 0.75 as storm brakes (batch 7, verified);
real options (batch 6): with memoryless on/off spells the best forgiveness
delay is 0 or infinity, never in between (argument, not tested).

## Partly explained
- U3 storage: storage x (fraction of players counted) is roughly constant
  (3,338 / 3,741 / 4,241; batch 5, Palm / base-stock). Re-fetch is not
  explained.
- U6: loss only at the failure instant follows structurally from repair
  only ever adding copies (batch 6 ruin theory, batch 7 RAID rebuild,
  batch 8 episodic manuscript loss). Consistency, not news.

## U1, the pile-up: five rival explanations, one test separates them
1. superlinear growth -> gelation / runaway (batch 1)
2. geometric "most probable" size law on the doubling ladder predicts
   ~75% for the busiest 10% (batch 2): fits the giants, not the even runs
3. neutral drift with a conserved total (batch 3, also batch 4 Ewens /
   Hubbell): even random split gives ~33%, brackets the even runs
4. reinforced response thresholds: having regrown predicts regrowing
   again, independent of size (batch 4)
5. self-exciting regrowth, Hawkes / Omori (batch 8): regrowth triggers
   regrowth; also bears on U4 rebounds
Test: one logged simulator run per rule recording every block size over
time and every regrowth (who, when, size). Fit P(regrow | size) for the
exponent (1 vs 2/3), P(regrow | regrew before) (4), the Hawkes branching
ratio (5), and final size distributions against (2) and (3).

## Ideas for rules (untested)
- Sterman supply line / bullwhip: count pending grows in visible coverage
  (batch 5; V7's coordinated growth already does something like it).
- Spacing effect (Cepeda 2008): re-check absent nodes on a geometric
  schedule instead of one flat delay (batch 8).
- Fisheries constant escapement: target margin that grows with staleness
  (batch 8).
- Global games (Morris-Shin 2002): re-derives "leave gently" (c-R)/c
  (batch 6); nothing new to test.

## Nothing found for
U2 (why Fly builds riskier layouts) in any field. U5 (settle-time scaling)
only weak predictions (log N vs N^2-N^3); needs runs at several N.
