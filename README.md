# Polite Shrink — safe dynamic sharding for Holochain's DHT

Every node in a Holochain network stores every piece of data, because sizing
each node's share safely has been an open problem since Holochain switched
dynamic sharding off in 2021 ([kitsune2 issue #160](https://github.com/holochain/kitsune2/issues/160)).
Full storage caps how large a network can grow.

Polite shrink is a rule for when a node may stop storing part of the data
without any part ever dropping below **R** copies. There is no coordinator,
and every node decides from its own view of the network, which may be out of
date.

> ### ✅ Accepted into the official TLA+ examples — 22 October 2026
> The formal model of V6 is now part of
> [**tlaplus/Examples**](https://github.com/tlaplus/Examples/tree/master/specifications/StaleViewShrink),
> the TLA+ project's own collection of specifications, after review by
> Stephan Merz, one of its maintainers ([the review](https://github.com/tlaplus/Examples/pull/243)).
> There, TLC, the TLA+ model checker, explores every possible ordering of
> events in the configurations checked: it confirms that V6 never lets a shrink
> take a sector below R and always makes progress, and it finds by itself the
> cascade that breaks the older rule.

## The three candidates: V6+V4, V7+V4 and V6r+V4

All three shrink by V6's rule (below). All three add **V4**, an expanding-ring repair:
if part of the data is short of copies and no nearby node is allowed to grow
into it, nodes further out step in, nearest first. Without it a range could
stay short after a large die-off (on the kitsune2 code: V7, 50 nodes, 40%
killed at once, 2 of 6 runs stuck below target). They differ in how nodes
**grow**:

- **V6+V4**: growth is not coordinated. Every node that sees a short range
  grows on its own.
- **V7+V4**: growth is coordinated too. A node announces the range it means to
  take, waits, and stands down if a lower-ID node is already taking it. A
  range down to one copy or none is still repaired at once.
- **V6r+V4**: as V6+V4, but a node grows only for copies that are really
  missing. V6+V4 and V7+V4 count a copy as gone as soon as its holder
  announces it will drop it; V6r+V4 waits until it has gone. Added in
  December 2026; see [below](#v6rv4-grow-only-for-real-gaps).

No candidate is best on every measure. A network can pick the one that fits
its priorities.

| | V6+V4 | V7+V4 | V6r+V4 |
|---|---|---|---|
| **Strengths** | Stores more than the target (about 7–8 copies per range at R = 5 in simulation), so a sudden die-off rarely takes every copy of a range at once: no data lost in 24 runs of a 30% storm (though a range fell to 2 copies), and 2 of 120 runs of a 40% die-off lost data, one of them because survivors shrank on an out-of-date picture ([results/scaling_loss_check.md](results/scaling_loss_check.md)). Probably the fastest back to target under churn on the code (below). Settles better after a network split heals. The V6 decision code has an exhaustive model check in Rust. | In simulation it transfers under a fifth as much data as V6+V4 (7–18%). At R = 5 it stores about 80% as much (5.6–5.9 copies per range); with the spare copy it needs (R = 6), storage is about the same as V6+V4 (6.6–6.8 copies). Spreads storage more evenly in simulation: after start-up the busiest 10% of nodes hold 35% of the data, against 92% under V6+V4. Lowest storage peaks during trouble, in simulation and on the code. Faster start-up. | On the code it has never come last on any measure in churn, die-off or a network split. It copies about a third as much as V6+V4 under churn and stores about the same as V7+V4. It was the fastest back to target after a 40% die-off and after a network split, with storage peaks within about 10% of V7+V4's. Under churn it spends far less time below target than V7+V4. No pile-up on a few nodes in calm periods (busiest 10% hold about 30% in simulation). No data lost in any run on the code. |
| **Weaknesses** | Its safety margin comes from storing more than R (7–8 copies per range against a target of 5), and the margin is not something you set. Storage piles up on a few nodes: the busiest 10% hold about 92% of the data in simulation, and the share grows with network size (32% at 12 nodes, 91% at 400; [results/scaling_v6v7.md](results/scaling_v6v7.md)); when a die-off does lose data it loses far more (157 vs 13 sectors per loss in simulation). A die-off within a node's view delay can lead survivors to shrink on an out-of-date picture (1 of 120 runs lost data that way). Copies about three times as much as V6r+V4 under churn and stores about half as much again. The only candidate to lose an item on the code (1 in 16 churn runs, cause unknown). | Lean storage means a die-off can kill every copy of a range at once: at R = 5 in simulation, 2 of 24 runs of a 30% storm and 8 of 120 runs of a 40% die-off lost data, all at the moment of the kill. So it needs R set one above the minimum (no loss in 24 runs at R = 6, which still allows a true rate up to about 14%). About 3–4× the time below target of the others under churn on the code, and slowest back to target after a die-off or a split. No exhaustive model check of its decision code in Rust. | The newest: days of testing on the code, against weeks for the others. In simulation every node that sees a real gap grows at once, so storage about doubled during trouble at 200 nodes; at 50 nodes on the code that did not happen, but larger networks are untested. Its storage is as lean as V7+V4's, so like V7+V4 it needs a spare copy (R one above the minimum): in heavy die-offs on the code at R = 5 its layout was about as fragile as V7+V4's (below). With the spare copy (R = 6) it is about as sturdy as V6+V4 at R = 5, but stores about 15% more than V6+V4 when the network is calm. Under churn on the code V6+V4 is probably faster back to target (about 1.3× over 20 runs, 2–3× in the two latest batches; batches vary a lot). Safe only with V6's re-check: on the older rule it lost the last copy. Not yet faced the adversary search. |
| **On the fork** | V6 is the default; turn on `expanding_repair` for V4 | turn on `coordinated_growth` and `expanding_repair` | turn on `real_only_growth` and `expanding_repair`, and set `share_floor` to 0.7 for even load (branch `feat/real-only-growth`) |

**Overall, V6r+V4 looks like the best compromise of the three**, on present
evidence. V6+V4 buys a little more speed under churn with about three times
the copying and half as much storage again, piled onto a few nodes. V7+V4 is
the cheapest in storage peaks but is slow to fill gaps everywhere it has been
tested; under churn on the code, at the same settings, V6r+V4 beat it on
every measure (about a third of its time below target, less copying, the
same storage), so V7+V4's one remaining edge is storage peaks in a die-off or
a split, where V6r+V4 was within about 10%. V6r+V4 is close to the best on
every measure and the worst on none.
It needs R set one above the minimum, as V7+V4 does
(measured on the code, below). With that spare copy it is about as sturdy as
V6+V4 in a heavy die-off and as fast to recover, still copies well under half
as much as V6+V4 under churn and stores about a fifth less while nodes come
and go, but stores about 15% more when the network is calm. The verdict is
provisional. It rests mostly on 50-node tests. At 100 nodes every rule
piled the load onto a few nodes; a fair-share floor (`share_floor` 0.7)
fixes that on the code, and V6r+V4 with the floor lost nothing in four
100-node die-offs (see "The fair-share floor" below). The
adversary search (docs/EXPLOITER_LEAGUE.md) found a weakness in simulation
that the code's recent-contact rule blocks for all three (see "Attacks"
below). A mostly calm network
that is short of disk may prefer V6+V4. A network that values recovery speed above all else and has disk and
bandwidth to spare may still prefer V6+V4.

Simulation figures are from [reports/REPORT_v7.md](reports/REPORT_v7.md), [results/v7_summary_C8.md](results/v7_summary_C8.md) and [results/v7_equal_storage.md](results/v7_equal_storage.md), and were measured without V4 unless a link says otherwise. The V6+V4 figures are for V6 with `announce_alongside`, the fork's default ("V6+alongside" in the results). An earlier version of this table quoted plain V6 (12–29 copies per range, busiest 10% holding 69%), which the fork does not run. V4 is left out of most simulation runs because V4 changes what happens after a die-off, not how much is stored day to day ([results/repair_v7.md](results/repair_v7.md)).

**Churn test on the kitsune2 code** (50 nodes, R = 5, 10 minutes of nodes
leaving and returning, about a quarter offline at a time, plus one burst
outage; [`sharding_churn.rs`](https://github.com/topeuph-ai/kitsune2/blob/feat/sharding-v6/crates/gossip/tests/sharding_churn.rs)).
No data was lost or unreachable in any run. This first comparison was run
before V6r+V4 existed and before the data-delivery fixes described further
down, so it has two columns; V6r+V4 is compared with both on the same, later
code in "Churn with the fix, all three candidates" below.

| average of 5 runs (seeds 1111–5555), with the recheck fix below | V6+V4 | V7+V4 |
|---|---|---|
| time below target (sector-seconds) | **852** (550–1,642) | 6,192 (4,076–8,130) |
| sectors copied | 29.3k (24.8k–34.1k) | **11.2k** (8.9k–13.8k) |
| mean stored during churn (sectors; floor 2,560) | 8.4k | **6.0k** |
| stored once everyone is back | 2.87k–2.95k | 2.81k–3.11k |

On time below target, copying and storage during churn the two never
overlap: the best run of one rule is worse than the worst run of the other.
V6+V4 spends about a seventh as long below target; V7+V4 copies about 40%
as much and stores about 30% less while churn lasts. The same five seeds
run before the fix gave the same picture (V6+V4: 1,233 below target, 28.3k
copied, 8.7k stored; V7+V4: 6,019, 14.2k, 6.8k). Before the fix, one V7+V4
run took longer to shrink back after churn (it ended at 4.2k, and a rerun
of the same seed ended at 2.9k); with the fix all five ended near 3k. Five
runs are too few to say the fix is the reason. Which matters more
depends on the network: where a lost copy costs more than bandwidth, V6+V4;
where bandwidth and storage are the constraint, V7+V4 or V6r+V4. In the later
three-way runs V6r+V4 copied and stored as little as V7+V4 while spending
about a third of V7+V4's time below target.

**When nodes lose their network** instead of going to sleep (they keep
running but reach no one), the churn test found a problem in kitsune2
itself, not in any of the rules. A node marks a peer "unresponsive" when a send
fails and will not contact it until the mark expires (up to 20 minutes). A
node that loses its network marks every peer it tries, and its peers mark
it; once back, neither side makes the first move. By the end of churn every
node had marked every other one and gossip had stopped. It recovered only
when the marks expired. The fork now fixes this in kitsune2's gossip
(`recheck_marked_interval_ms`, on by default): every 30 seconds a node
tries one peer it has marked, and any message from a peer lifts the mark,
so one contact clears both sides. (The churn test runs it every 2 seconds
to fit its short timescale.) Same seed, before and after the fix:

| lost-network churn, seed 4444 | V6+V4 | V7+V4 | V6r+V4 |
|---|---|---|---|
| stored at the end (normal ≈ 2.9k) | 9.2k → **3.0k** | 6.9k → **3.1k** | 7.3k → **3.1k** |
| time below target (sector-seconds) | 642 → **336** | 8,652 → **3,072** | 1,768 → **732** |
| marks held both ways at the end | 1,722 → **0** | 1,722 → **0** | not counted |
| sectors copied | 12.8k → 41.7k | 5.5k → 27.8k | 5.4k → 20.2k |
| items lost (checked against the written record) | not checked | not checked | 11 → **0** |

Copying rises because the network is no longer frozen. V6r+V4 was run
later, on the newer code with the data-delivery fixes and the check against
the record of everything written (described below). Without the fix it lost
11 new items: each was written by a node that later left for good, and no
other node ever got a copy, because gossip had stopped. This test writes new
data without publishing it, as no Holochain app would, and the V6+V4 and
V7+V4 runs came before that check existed, so they could not have shown such
losses. With the fix nothing was lost. One seed per rule so far. In asleep mode (the table above) the fix
changes little: marks there were rare to begin with.

**Claimed copies that did not hold the newest data.** The tests now check
what each node really holds, not just the range it claims: they write new
data during the run and count a copy only if it holds everything in its
range that is more than 30 seconds old. This found a second problem in
kitsune2 itself, not in any of the rules. kitsune2 sends recent data (roughly the
last 15–30 minutes) only as "everything new since last time", with one
bookmark per partner, not one per range. A node that widens its range keeps
the old bookmark, so it is never sent recent data its partner already had in
the new range, and the hash check that would catch the gap leaves out data
that recent. The node claims the range anyway. kitsune2's own code notes the
gap as a to-do (`update_new_ops_bookmark` in `respond.rs`). In a die-off test
(50 nodes, R = 5, 40% killed), before the fix, sectors were still short of
copies when the count said everything was back at R in 6 of 8 V6+V4 runs and
1 of 10 V7+V4 runs; once, 16 sectors stayed short for the full 5 minutes the
test watched. The fork now fixes this in kitsune2's gossip: a node remembers
which ranges each partner's bookmark covered and, if it has since widened,
asks that partner again for the last 30 minutes. With the fix there were no
hidden shortfalls in 10 die-off runs and 4 churn runs, and the real heal
time after the die-off was 4–8 s for V6+V4 and 9–27 s for V7+V4 (V6r+V4,
added later on the same fixed code, averaged 4.8 s; see "Sudden die-off on
the code" below). A test that
shows the gap on its own: `widened_arc_misses_recent_data` in
[`sharding_false_sync.rs`](https://github.com/topeuph-ai/kitsune2/blob/feat/sharding-v6/crates/gossip/tests/sharding_false_sync.rs)
(with the fix the widened node gets the data in 0.3 s; without it, not within
3 minutes).

**Churn with the fix, all three candidates** on the same code and the same
five seeds (1111–5555), with new data written during churn (branch
`feat/real-only-growth`; V6r+V4 is `real_only_growth` on). V7+V4 ran the
five seeds twice (10 runs); V6+V4 and V6r+V4 ran them four times (20 runs).

| average (range), with both fixes | V6+V4 (20 runs) | V7+V4 (10 runs) | V6r+V4 (20 runs) |
|---|---|---|---|
| time below target (sector-seconds) | **1,540** (242–4,233) | 6,340 (2,222–10,908) | 1,950 (502–3,612) |
| sectors copied | 29.0k (21.6k–34.2k) | 13.0k (10.1k–15.2k) | **10.0k** (7.4k–12.6k) |
| mean stored during churn (sectors; floor 2,560) | 8.6k (7.4k–10.0k) | 6.2k (5.3k–7.0k) | 6.0k (5.5k–7.1k) |
| items lost (runs checked against the record of everything written, see below) | 1 in 16 runs | 0 in 5 | 0 in 15 |

V6r+V4 spent less time below target than V7+V4 in all 10 runs where both
ran, and copied the least of the three in 9 of 10. On time below target
V6+V4 beat V6r+V4 in 9 of the first 10 pairings but only 5 of the next 10
(averages 1,605 against 1,590 in that set), so its lead is smaller than the
first runs suggested and may be noise. The copying and storage gaps held in
every set. On storage V6r+V4 and V7+V4 are level: V6r+V4 stored less in 4 of the
first 5 runs but only 2 of the second 5. **The runs are not exactly
repeatable.** A seed fixes which nodes leave and return and when, not how
gossip interleaves, so the same seed can give quite different figures (V7+V4
averaged 4,900 sector-seconds below target in the first set and 7,780 in the
second). Treat differences smaller than about a third as noise.

**Data truly lost.** The second set of runs checked every item the test
wrote against a record kept by the test, so data gone from every node counts
as lost (earlier checks compared only against what the nodes still held and
could not see it). One V6+V4 run (seed 3333) lost one item; the old "lost"
count, which looks at claimed ranges, said 0. The churn test now has a
diagnostic that says whether a lost item's only holder left for good before
gossip copied it (no rule can prevent that) or the rule let every holder
drop it. With it on, 21 more runs (V6+V4 and V6r+V4, all five seeds twice,
plus a rerun of seed 3333) lost nothing, so the cause of that one loss is
still unknown; it is rare (1 in 16 V6+V4 runs). Brief spells where a sector
was counted at target but truly one copy short showed up with all three
rules. That counting lag is explained below; it was mostly an artefact of
the test.

**The counting lag, explained.** Forcing tests (two nodes, timing
controlled; `sharding_lag.rs` on the fork) found four causes, none of them
in the sharding rules:

1. **A bookmark race.** A node that grew while a gossip request was in
   flight recorded the wider range, so recent data in the new part was
   skipped. Fixed on the fork.
2. **A dropped fetch.** A node that heard of new data from a peer that then
   went quiet dropped the request and asked no one else, leaving it to a
   background check that runs about every 30 minutes. Fixed on the fork: the
   data now arrives in 0.2–0.3 s instead of not within 60 s.
3. **Claiming before the newest data arrives.** kitsune2 lets a node claim a
   range once data fingerprints match, and those fingerprints leave out the
   last 15–30 minutes. Not changed: it is a design question for kitsune2.
4. **The author drops the only copy.** A node that writes new data, then
   shrinks away from that range before anyone has copied it, strands it:
   gossip only covers ranges both sides claim (never delivered within 60 s
   in 3 of 3 runs). Plain kitsune2 has no retry for this. Holochain does: it
   publishes each new item to the nodes responsible for it and re-publishes
   every 1–5 minutes until 5 have confirmed receipt (Holochain 0.7.2,
   `publish_dht_ops_workflow`).

Cause 4 was the main one in the churn test, which wrote new data straight
into the author's store without publishing it, as no Holochain app would.
With Holochain-style publishing switched on in the test
(`CHURN_HC_PUBLISH=1`), 10 churn runs (V6+V4 and V6r+V4, seeds 1111–5555)
showed one 5-second spell of one hidden sector in all, against 3 of 10 runs
(up to 436 sector-seconds) just before. Every new item reached 5 holders on
the first send and nothing was lost.

| with Holochain-style publishing, average of 5 seeds | V6+V4 | V7+V4 | V6r+V4 |
|---|---|---|---|
| time below target (sector-seconds) | **775** (392–1,268) | 4,502 (2,269–8,264) | 2,358 (992–4,107) |
| sectors copied | 30.9k | 12.7k | **9.5k** |
| mean stored during churn | 9.2k | 6.2k | **6.0k** |
| hidden shortfalls | one 5 s spell | one 5 s spell | none |
| items lost | 0 | 0 | 0 |

(V7+V4 was run a day later on the same code and seeds.)

V6+V4 was faster back to target in this batch and the one before (1,025
against 1,968), after being level over the 10 runs before that, so it is
probably the faster of the two under churn. The copying and storage gap is
the same as in every batch.

Churn is gentle trouble (a few nodes at a time, one burst of 6–8).

**Sudden die-off on the code** (50 nodes, R = 5, 40% killed at once, repair
on, 5 runs per rule, storage watched for 90 s after the heal):

| average of 5 runs | V6+V4 | V7+V4 | V6r+V4 |
|---|---|---|---|
| stored before the kill | 2,833 | 2,754 | 2,730 |
| peak storage after the kill | 3,880 (worst 5,384) | **3,164** | 3,342 (worst 3,744) |
| seconds back at target | 5.4 | 15 | **4.8** |
| time truly below target (sector-seconds) | 1,348 | 3,694 | **1,343** |
| runs with sectors nobody claimed at the kill | 1 of 5 | 0 | 0 |

The storage stampede that simulation predicted for V6r+V4 (about twice
V7+V4's peak) did not appear: its peak was about 6% above V7+V4's and below
V6+V4's. The simulation compared V6r+V4 at R = 7 with 200 nodes; here all
three ran at R = 5 with 50 nodes, so larger networks are still untested.
These die-off runs predate the check against the written record, so data
lost from every survivor would not have shown in them. In four further
die-offs killing 70% (V6+V4 only), two lost data the old check missed (2 and
21 sectors of new data on no survivor's disk); the check now catches it.

**Heavy die-off without the spare copy** (50 nodes, R = 5 for all three,
repair on; 60% killed, 3 runs per rule, and 70% killed, 4 runs per rule;
checked against the written record). Before each kill the test also tried
10,000 random kills of the same size on the settled layout and counted how
often one would leave some sector with no holder. That measures fragility
far better than one real kill:

| | V6+V4 | V7+V4 | V6r+V4 |
|---|---|---|---|
| a random 60% kill leaves a sector with no holder | **~13%** of draws | ~52% | ~50% |
| a random 70% kill leaves a sector with no holder | **~46%** | ~85% | ~81% |
| real runs that lost new data | 3 of 7 (8–23 items) | 2 of 7 (8–10) | 3 of 7 (5–13) |
| back at target | 7–18 s | 15–20 s | **5–8 s** |

Two estimates (one V7+V4, one V6r+V4) were taken while storage was briefly
far above normal and are left out. V6r+V4 stores as leanly as V7+V4 and is
about as fragile, so it needs the same spare copy. V6+V4's extra copies make
its layout much sturdier, though in these few real kills it lost data as
often as the others: seven runs per rule cannot rank them, and at 70% killed
any rule at R = 5 can lose data.

**The same die-off with the spare copy** (V7+V4 and V6r+V4 at R = 6, V6+V4
still at R = 5; otherwise as above):

| | V6+V4 (R = 5) | V7+V4 (R = 6) | V6r+V4 (R = 6) |
|---|---|---|---|
| a random 60% kill leaves a sector with no holder | ~27% (swings 4–49% between runs; both batches) | ~28% | ~28% |
| a random 70% kill leaves a sector with no holder | ~54% (both batches) | ~60% | ~62% |
| real runs that lost new data | 2 of 7 (6 and 18 items) | 2 of 7 (3 and 5) | 3 of 7 (4–12) |
| stored when calm, before the kill | **~2,780** | ~3,230 | ~3,280 |
| peak after the kill | ~3,400 | ~3,390 | ~3,680 |
| back at target | **5–9 s** | 16–18 s | **5–10 s** |

With the spare copy all three are about equally fragile; the price is about
15–18% more storage than V6+V4 when calm. Two estimates taken while storage
was briefly far above normal are left out again.

**Churn with the spare copy** (50 nodes, Holochain-style publishing, repair
on, seeds 1111–5555; V6+V4 at R = 5 against V7+V4 and V6r+V4 at R = 6):

| average of 5 runs | V6+V4 (R = 5) | V7+V4 (R = 6) | V6r+V4 (R = 6) |
|---|---|---|---|
| sectors copied | 29,500 | 14,000 | **11,600** |
| mean stored during churn | 9,100 | 7,200 | **7,100** |
| time below its own target (sector-s) | **1,360** | 7,450 | 2,230 |
| stored once everyone is back | **2,980** | 3,430 | 3,380 |
| data lost | none | none | none |

So the spare copy does not cancel V6r+V4's main strength: while nodes come
and go it still copies about 0.4× as much as V6+V4 and stores about a fifth
less. Time below target is measured against each rule's own target, so
V6r+V4 is held to 6 copies and V6+V4 to 5; V6+V4 was still ahead on 3 of 5
seeds. At the same spare copy, V6r+V4 beat V7+V4 on every churn measure:
about a third of its time below target (better on all 5 seeds), less
copying and the same storage.

**Network split on the code** (50 nodes, R = 5, cut into two halves of 25 for
120 s and then healed, no other churn, repair on, new data written
throughout, checked against the written record; seeds 1111–3333, one run
each; test switch `set_mem_transport_partition`, `CHURN_SPLIT_*` in
`sharding_churn.rs`):

| average of 3 runs | V6+V4 | V7+V4 | V6r+V4 |
|---|---|---|---|
| time below target within each half (sector-seconds) | 4,530 | 10,386 | **4,037** |
| peak storage during the split, against before | 2.48× | **2.21×** | 2.44× |
| sectors copied | 4,700 | **3,500** | 4,000 |
| slower half back at target | 8 s | 21 s | **6 s** |
| storage back within 10% after the heal | 37 s | 37 s | **32 s** |
| data lost | none | none | none |

Simulation had V6r+V4 peaking at about twice V7+V4's storage in a 50/50 split
and copying about three times as much. On the code the gaps were about 10%
and 15%, and V6r+V4 stored and copied less than V6+V4. Much of the peak is
unavoidable: each half must rebuild R copies on its own, so any rule needs
at least about 1.8× during an even split. In one run per rule a sector ended
one copy short while counted at target (the counting lag explained above; this test wrote data without publishing it).
Three runs per rule is a small sample.

**Attacks: the exploiter league, then the real code.** An automated
attacker ([docs/EXPLOITER_LEAGUE.md](docs/EXPLOITER_LEAGUE.md)) searched the
simulator for kill-and-delay schedules that make a rule lose data, within
fair limits (it may never kill the last copy itself). Its strongest pattern:
kill most holders of one region at once, while shrinks are in progress, and
hide the deaths for longer than the shrink wait. The last true holder then
shrinks away on a stale picture.

- **In the simulator it worked against all three rules** (V6+V4 and V6r+V4
  most, V7+V4 once in the random-wait runs:
  [results/league.md](results/league.md),
  [results/league2.md](results/league2.md),
  [results/jitter.md](results/jitter.md)). A longer or random shrink wait
  reduced it but did not close it.
- **The simulator lacked a rule the real code has:** a shrink counts only
  holders heard from within the current wait (`require_recent_contact`, on
  by default since October). With that rule added to the simulator, losing
  runs under the archived attacks fell from 14 to 5 for V6+V4, from 3 to 1
  for V6r+V4 and from 1 to 0 for V7+V4
  ([results/recent.md](results/recent.md)). Most of the remaining cases are
  a death within one wait of the last contact, which nothing can tell from
  a slow node.
- **On the real code the attack did no harm** (50 nodes; wave 1 kills 20% at
  random; wave 2 kills 30% clustered around one region the moment 5 or more
  shrinks are in progress, with the deaths hidden; `SCALE_KILL2_*` in
  `sharding_scale.rs`):

| 3 runs per rule, deaths hidden 90 s then revealed | V6+V4 (R = 5) | V7+V4 (R = 6) | V6r+V4 (R = 6) | V6r+V4, recent-contact off |
|---|---|---|---|---|
| shrinks in progress when wave 2 hit | 10–16 | 2–11 | 11–26 | 23 |
| sectors left with no live holder | 0 | 0 | 0 | **217** |
| back at target after the reveal | 3–10 s | 11–16 s | 6–10 s | 9 s |
| data lost | none | none | none | none on disk; 12 sectors ended a copy short while counted at target |

With the deaths hidden to the end of the run (a second batch, same design),
no rule shrank on the dead holders and none lost data; the control left
123 sectors with no live holder. No rule recovered in that batch, because
growth waits until a death is detected. So the attack's weakness is real in
the simulator but blocked on the code by the recent-contact rule, for all
three rules, and the control shows that rule is what blocks it. The
defending side, a settings search that only accepts gains that lose no
data and make no cost worse, is designed in
[docs/TUNING_LEAGUE.md](docs/TUNING_LEAGUE.md).

### V6r+V4: grow only for real gaps

**Why it exists.** Under V6+V4, the storage pile-up on a few nodes comes from
precautionary growth. In calm periods, every ordinary grow in simulation (1,356
across 4 worlds) was triggered by a node announcing it would drop data, never
by a copy actually missing ([results/handover.md](results/handover.md)). The
nodes that grow are those already wide, so the pile-up feeds itself. The
kitsune2 code does the same: its grow check counts announced drops as already
gone. With real-only growth, the busiest 10% of nodes hold about 30% of the
data instead of 93%.

**The trade-off it brings is a stampede.** When a real gap opens, every node
that sees it grows at once. That is why V6r+V4 recovers fastest, and also
why its storage briefly about doubles during trouble. Turn-taking (V7) removes
the stampede but also the speed: V7+V4 with real-only growth (V7r+V4) behaves
almost exactly like V7+V4 (about 4% less storage, slightly more time below
target, same recovery), so it is not offered as a separate candidate
([results/three_rules_v7r.md](results/three_rules_v7r.md)).

**Four-scenario comparison** (simulation: 200 nodes, 48 worlds per scenario,
the same worlds for every rule, storage roughly matched: R = 5 for V6+V4,
R = 7 for the others; [results/three_rules.md](results/three_rules.md)):

| | V6+V4 (R5) | V7+V4 (R7) | V6r+V4 (R7) |
|---|---|---|---|
| runs losing data, 30% die-off with dead nodes still visible for 24 / 96 ticks | 1/48, 3/48 | 0, 0 | 0, 0 |
| time below 5 copies after that die-off (sector-ticks, 24-tick case) | 14,489 | 14,396 | **7,658** |
| ticks until none below 5 (median, 24-tick case) | 71 | 119 | **66** |
| time below 5 under steady churn | 15,967 | 1,569 | **1** |
| peak storage after the die-off | 4,544 | **4,124** | 7,987 |
| peak storage during a 50/50 network split | 8,740 | **8,269** | 17,604 |
| data copied during three short splits | 20,738 | **9,479** | 29,671 |

None of the three lost data in the splits, under message loss or under steady
churn. Storage settles back to the same level for all three once things calm
down. V6+V4's losses here fit a wider pattern. Its storage is concentrated on
a few nodes, so a die-off loses data less often (1% vs 3% of simulated 40%
die-offs against V7+V4 at equal storage), but loses far more when it does
(157 vs 13 sectors per loss; [results/per_range.md](results/per_range.md)).
This matches what the copysets paper found for cloud storage (Cidon et al.,
USENIX ATC 2013).

**Safe only with V6's re-check.** On the kitsune2 code, real-only growth on
the older V3 rule (no re-check) let four nodes drop the same range and lost
the last copy; under V6 the re-check stopped one of them and a copy survived
(`forced_cascade_masked_by_fast_regrow` in `sharding_cascade.rs`).

**On the code:** the `real_only_growth` option (off by default), on the fork
branch `feat/real-only-growth` (built on `feat/sharding-v6`). The full sharding
test suite passes with it on, alone and with `coordinated_growth`. A one-hour
chaos test (four 15-minute runs, about 190 random kills and joins) saw no copy
dip below target after a death, and no data lost. In the churn test on the
code it copied the least of the three (about a third of V6+V4) and spent
well under V7+V4's time below target; in a 40% die-off on the code it healed
fastest and its storage peak was close to V7+V4's; in a 50/50 network split
on the code it again healed fastest, and the stampede simulation predicted
did not appear (see "Churn with the fix, all three candidates", "Sudden
die-off on the code" and "Network split on the code" above).

**Open for all three:** a node that sees no peers holds everything; copying sometimes stalls; starting from zero storage and runs over 50 nodes on the
code are not yet tested.

### The fair-share floor: even load, and what it costs in a die-off

**The problem.** At 100 nodes on the code, every rule ended with a few nodes
holding almost everything: the busiest 10% held 60–97% of all copies and a
typical node held one sector. A per-node trace (V6r+V4, all nodes starting
full) showed why. It was not lag: every node's lag estimate sat at the test's
2-second cap. It was shrink races. Nodes that won their first races kept
halving, nine times, from the whole ring to one sector (86 nodes; about 2
of 11 attempts cancelled). Nodes that kept losing (6–9 of 9–10 attempts
cancelled) started later and were left wide; three even grew back to the
full ring when the small nodes had pushed coverage down to R. Nothing in the
rules stops a node shrinking far below its fair share.

**The floor.** `share_floor` (fork, off by default): an agent does not
announce a shrink if its arc afterwards would be smaller than
`share_floor × ring × R / visible agents`. It only ever stops a shrink, so it
cannot reduce copies. Use **0.7**, not 1: arcs come in powers of two, and a
floor of 1 holds every node one size up whenever the fair share sits just
above a power of two (at R = 7 and 100 nodes, storage nearly doubled:
3,800 → 6,450 in simulation). 0.7 lets a node settle at the power of two
nearest its share; at R = 5 and 6 it gives the same result as 1.

On the code, 100 nodes, all starting full, then a 60% die-off:

| | floor | busiest 10% | typical node | stored | grows | real 60% kill |
|---|---|---|---|---|---|---|
| V6r+V4 (R = 6) | off | 89–94% | 1 sector | 3,330 | 11 | 28 new items lost in one run of two |
| V6r+V4 (R = 6) | 1.0 | 27% | 32 | 3,970 | 0 | nothing lost, back at R in 6 s |
| V6r+V4 (R = 6) | 0.7, four runs | 27–34% | 32 | 3,970–4,380 | 0 | nothing lost in any, back at R in 6 s |
| V6+V4 (R = 5) | off | 76% | 1 | 3,030 | — | nothing lost |
| V6+V4 (R = 5) | 1.0 | 27% | 32 | 3,940 | 0 | 3 new items lost |

In simulation ([results/share_floor_07.md](results/share_floor_07.md)) the
floor also cuts V6+V4's copying sharply (13,000 → 900 at 200 nodes, its
pile-up gone) and, for both rules, the time below target and the storage peak
after a hidden die-off and under churn. No data was lost in any simulated
run. The split was not covered.

**What it costs: the copyset effect.** In a lopsided layout every sector
shares the same few full nodes, so a random kill only empties a sector if it
gets all of them: rare, but then it empties most of the ring. In an even
layout each sector has its own small group of holders, so some group losing
all its members is more likely, but each loss is small. (Cidon et al.,
"Copysets", USENIX ATC 2013.) Expected loss is set mainly by R and storage,
and the floor does not raise it. Simulation, 100 nodes, 60% killed at random
([results/copyset_risk_07.md](results/copyset_risk_07.md)):

| | floor | chance some sector is emptied | sectors emptied when it happens | expected sectors lost |
|---|---|---|---|---|
| V6+V4 (R = 5) | off | 9% | 228 | 19.5 |
| V6+V4 (R = 5) | 0.7 | 43% | 41 | 17.6 |
| V6r+V4 (R = 6) | off | 49% | 37 | 17.8 |
| V6r+V4 (R = 6) | 0.7 | 35% | 39 | 13.7 |

With even load and arcs that must be contiguous, the number of distinct
holder groups cannot fall much below N / R, and power-of-two blocks already
come close. So "even load" and "rare losses" cannot both be had from the
layout alone. Which matters more depends on the data: a frequent small loss
may be worse than a rare large one.

**Pinned nodes.** A few nodes set to `pinned` (always hold the full ring)
are shared by every sector, like the full nodes of a lopsided layout. In
simulation (floor 0.7, 100 nodes, 60% killed;
[results/pinned_risk.md](results/pinned_risk.md)), V6r+V4 at R = 6:

| pinned nodes | stored | chance some sector is emptied, pinned can die | expected loss | pinned survive |
|---|---|---|---|---|
| 0 | 3,750 | 35% | 13.7 | — |
| 2 | 4,290 | 20% | 9.0 | 0% |
| 3 | 4,700 | 14% | 6.4 | 0% |
| 5 | 5,610 | 5% | 2.7 | 0% |

Each pinned node costs about one full copy. If pinned nodes fail like any
other, two of them are worth about the same as raising R by one (R = 7 with
the floor: 4,150 stored, 22%, 8.2). They are a real gain only when they are
more reliable or kept elsewhere: then a mass die-off of ordinary nodes
cannot empty any sector. That is a deployment choice, not a protocol change.

## The rule: V6, "patient lowest"

1. **Announce** that you intend to drop a range, unless a lower-ID node is
   already announcing an overlapping one.
2. **Wait** at least as long as your information can be out of date.
3. **Re-check**, counting every other announcer as already gone, and only
   holders you have heard from within the wait. If at least R copies remain,
   drop the range.
4. If not, and only higher-ID announcers stand in the way, **keep your
   announcement up and re-check shortly**; otherwise withdraw it.

The ID order decides only who waits, never who is assumed to stay, so several
nodes can drop at once when the margin allows. The rule, its assumptions and
what backs each claim are on one page: **[SPEC_V6.md](SPEC_V6.md)**.

## Status

- **Implemented** in Rust on a kitsune2 fork, branch
  [`feat/sharding-v6`](https://github.com/topeuph-ai/kitsune2/tree/feat/sharding-v6),
  behind kitsune2's existing `sharding` feature flag. V6 is the default there.
  CI runs every sharding test on each change.
- **Formally specified** in TLA+ ([`spec/StaleShrink.tla`](spec/StaleShrink.tla)),
  and accepted into the official TLA+ examples collection after review by
  Stephan Merz ([in the collection](https://github.com/tlaplus/Examples/tree/master/specifications/StaleViewShrink);
  [the review](https://github.com/tlaplus/Examples/pull/243), merged 22 October 2026).
- **Not merged upstream.** It is offered to the kitsune2 maintainers on
  [#160](https://github.com/holochain/kitsune2/issues/160).
- **V7 and V4 are on the same branch**, merged from the V7 work, each behind
  its own switch, both off by default. V7 adds a ceiling so that growing is
  coordinated as well as shrinking; V4 is the repair described above. See
  [reports/REPORT_v7.md](reports/REPORT_v7.md) and
  [results/repair_v7.md](results/repair_v7.md).
- **V6r+V4** is the `real_only_growth` option, off by default, on branch
  [`feat/real-only-growth`](https://github.com/topeuph-ai/kitsune2/tree/feat/real-only-growth).
  That branch is `feat/sharding-v6` plus this option, two fixes for the
  counting lag, and the newer real-code tests (split, attack, and the data
  checks in churn and die-off). It was brought
  up to date with upstream kitsune2 in December 2026.

## Try it

```bash
git clone -b feat/sharding-v6 https://github.com/topeuph-ai/kitsune2.git && cd kitsune2   # needs git + rustup
cargo test -p kitsune2_gossip --features sharding --lib sharding           # unit tests + exhaustive model check of the real code
cargo test -p kitsune2_gossip --features sharding --test sharding_cascade  # the staggered cascade: V3 loses a copy, V6 keeps one
cargo test -p kitsune2_gossip --features sharding --test sharding_upgrade  # rollout alongside nodes that never shrink
```

What each test checks, and what a pass means:
[SHARDING_V6.md](https://github.com/topeuph-ai/kitsune2/blob/feat/sharding-v6/SHARDING_V6.md)
on the fork.

The three candidates, on branch `feat/real-only-growth`. These tests run by
hand (`--ignored`) and take 5–15 minutes each. Pick the rule with
`CHURN_RULE=v6` or `v7` (churn) or `SCALE_RULE=default` or `v7` (die-off),
and add `SHARDING_REAL_ONLY=1` for V6r+V4:

```bash
git clone -b feat/real-only-growth https://github.com/topeuph-ai/kitsune2.git && cd kitsune2
T="cargo test -p kitsune2_gossip --features sharding"
$T --test sharding_lag                                               # the counting-lag forcing tests (two nodes)
CHURN_RULE=v6 CHURN_REPAIR=1 SHARDING_REAL_ONLY=1 CHURN_HC_PUBLISH=1 \
  $T --test sharding_churn -- --ignored --nocapture                  # 10 min of churn, V6r+V4
CHURN_RULE=v6 CHURN_REPAIR=1 CHURN_SPLIT_AT_S=60 CHURN_SPLIT_PCT=50 \
  $T --test sharding_churn -- --ignored --nocapture                  # a 50/50 split, V6+V4
SCALE_RULE=default SCALE_TARGET=6 SCALE_REPAIR=1 SHARDING_REAL_ONLY=1 SCALE_KILL_PCT=60 \
  $T --test sharding_scale -- --ignored --nocapture                  # a 60% die-off, V6r+V4
SCALE_RULE=default SCALE_TARGET=6 SCALE_REPAIR=1 SHARDING_REAL_ONLY=1 SCALE_KILL_PCT=20 \
  SCALE_KILL2_PCT=30 SCALE_KILL2_MODE=cluster SCALE_KILL2_UNDETECTED=1 SCALE_KILL2_PENDING=5 \
  SCALE_KILL2_HIDE_S=90 $T --test sharding_scale -- --ignored --nocapture   # the targeted attack
```

Every option is described at the top of each test file.

## Evidence

| claim | evidence |
|---|---|
| No shrink takes a sector below R, in every schedule | Exhaustive model check of the real Rust decision code: no failure in any schedule up to 6 nodes, and none in 906 million with a death at any moment. TLC agrees on the TLA+ spec ([results/rust_fork_v6.md](results/rust_fork_v6.md), [spec/](spec/)) |
| It holds on a real network stack | Node-death storms over kitsune2's in-memory and iroh transports, 8–32 nodes: no sector ever left without a holder. The staggered cascade forced on the real code: the old rule (V3) loses a copy, V6 does not |
| It holds under churn | One hour of random kills, joins and stale views: 210 kills, 1,630 shrinks, no failure ([§11](results/rust_fork_v6.md)) |
| It holds when deaths go unnoticed | With deaths never detected, the rule without the recent-contact check fails on every seed; with it, none does ([§12](results/rust_fork_v6.md)) |
| It holds against a targeted attack | The simulator's strongest attack (clustered deaths, hidden, timed to land while shrinks are in progress), replayed on the code: no sector left without a holder for any rule, against 217 with the recent-contact check off (see "Attacks" above) |
| It holds on the code at 50 nodes | Churn, sudden and clustered die-offs, a 50/50 split and a targeted attack, all three candidates, every item checked against the record written: losses only at 60–70% die-offs, or before Holochain-style publishing ([TEST_LEDGER.md](TEST_LEDGER.md#the-three-candidates-on-the-real-code-novdec-2026)) |
| The tests can fail | 18 deliberately planted bugs, all caught; and a control with too short a wait fails every time ([§9](results/rust_fork_v6.md)) |
| Load stays even at 100 nodes | With the fair-share floor (0.7), V6r+V4 on the code: busiest 10% hold 27–34% (89–94% without), a typical node 32 sectors (1 without), no grows, and no data lost in four 60% die-offs, back at target in 6 s (see "The fair-share floor" below) |
| It does not cost much | At 200 simulated nodes: storage close to V3's, about 3× less sync traffic, and 2–8× less time below R ([results/v6_summary.md](results/v6_summary.md)). On the code, under churn at 50 nodes, V6r+V4 copies about a third as much as V6+V4 and stores about a third less, for similar time below target (see "Churn" above) |

Every test and its result: **[TEST_LEDGER.md](TEST_LEDGER.md)**.

## Limits

- **Nodes that lie** about what they store defeat any rule that trusts
  declarations, once there are R of them. The defence (checking that nodes
  can actually serve what they claim) is simulated, not built.
- **A brief dip is possible right after a death:** a node can still count a
  holder that died within the last wait, because nothing can tell "dead" from
  "slow" sooner. It never removes data; kitsune2 does not delete stored data
  when a node shrinks.
- **Scale:** exhaustive checks stop at 6 nodes. The three candidates are
  tested at 50 nodes on one machine, with first runs at 100; the iroh
  storm tests stop at 32 nodes. There is no wide-area test.
- **Even load needs the fair-share floor, and has a price.** Without it, at
  100 nodes the busiest 10% of nodes hold 60–97% of all copies. With
  `share_floor` 0.7 they hold 27–34% on the code. Even load makes a mass
  die-off more likely to empty some sector, though it empties far fewer and
  the expected loss does not rise (see "The fair-share floor"). The floor is
  tested at 100 nodes on the code (four runs of V6r+V4, one of V6+V4) and up
  to 200 in simulation; not under churn or a split on the code.
- **The policy is not decided here.** How many copies R a network needs, and
  the tuning around it, belong to whoever knows what the network carries.
  What any policy must respect: [docs/policy-constraints.md](docs/policy-constraints.md).

## What's in this repository

| | |
|---|---|
| [SPEC_V6.md](SPEC_V6.md) | the rule, assumptions and guarantees on one page |
| [TEST_LEDGER.md](TEST_LEDGER.md) | every test and its result, up to October 2026; the December real-code tests are in the sections above |
| [results/](results/) | measured results; [rust_fork_v6.md](results/rust_fork_v6.md) covers the Rust implementation, [repair_v7.md](results/repair_v7.md) the V4 repair, and the exploiter league is in [league.md](results/league.md), [league2.md](results/league2.md), [jitter.md](results/jitter.md) and [recent.md](results/recent.md) |
| [reports/](reports/) | the full write-ups: how V6 was reached ([REPORT_stale_views.md](reports/REPORT_stale_views.md)), V7 and splits ([REPORT_v7.md](reports/REPORT_v7.md)), carrying the shrink intent in the agent info ([REPORT_agentinfo_encoding.md](reports/REPORT_agentinfo_encoding.md)), mixed-version rollout ([REPORT_rolling_upgrade.md](reports/REPORT_rolling_upgrade.md)), where losses come from ([REPORT_mz_decomposition.md](reports/REPORT_mz_decomposition.md)), and the first two study stages ([stage 1](reports/REPORT_stage1.md), [stage 3](reports/REPORT_stage3.md)) |
| [spec/](spec/) | the TLA+ specifications and the Python model checkers; [spec/v7/](spec/v7/) holds the floor-and-ceiling (V7) specs |
| [sim/](sim/) | the Python simulator ([`polite_shrink.py`](sim/polite_shrink.py)), the three-candidate simulator ([`three_rules.py`](sim/three_rules.py)), the exploiter league ([`league.py`](sim/league.py), [`league2.py`](sim/league2.py), [`jitter.py`](sim/jitter.py), [`recent.py`](sim/recent.py)) and every study script. Run them from the top folder, e.g. `python sim/run_experiments.py`; pinned versions in [requirements.txt](requirements.txt) |
| [wind_tunnel/](wind_tunnel/) | measurements of the earlier V3 port over real iroh transport |
| [docs/](docs/) | the idea in one page ([CORE_IDEA.md](docs/CORE_IDEA.md)); how claims are graded ([METHOD.md](docs/METHOD.md)); [how to reproduce](docs/REPRODUCE.md); the [history and full record](docs/history.md); what any policy must respect ([policy-constraints.md](docs/policy-constraints.md)); the designs for the [exploiter league](docs/EXPLOITER_LEAGUE.md) and the [tuning league](docs/TUNING_LEAGUE.md); [related work](docs/RELATED_WORK.md) and a [statistics reading](docs/RELATED_regularisation.md); the screen of other fields' mathematics ([cross_field_scan/](docs/cross_field_scan/SUMMARY.md)); upstream tracking ([PROVENANCE.md](docs/PROVENANCE.md)); naming notes ([NAMING.md](docs/NAMING.md)); and the original V3 port design ([kitsune2_port_design.md](docs/kitsune2_port_design.md), historical) |
| **The Rust code** | not here: on the kitsune2 fork, branch [`feat/sharding-v6`](https://github.com/topeuph-ai/kitsune2/tree/feat/sharding-v6) (V6, V7, V4) and [`feat/real-only-growth`](https://github.com/topeuph-ai/kitsune2/tree/feat/real-only-growth) (all three candidates, the counting-lag fixes, and the newer split, attack and data-check tests). What each test checks: [SHARDING_V6.md](https://github.com/topeuph-ai/kitsune2/blob/feat/real-only-growth/SHARDING_V6.md) |

`REPORT_stage3.md`, `bee_radius_sim.py` and `verified_coverage_sim.py` at the
top level are pointers left by the October 2026 reorganisation, so that old
links still work.

## Background

In Holochain's 2021 sharding tests, nodes reacting to each other's storage
changes from slightly stale information oscillated: the
["hallway dance"](https://blog.holochain.org/testing-sharding/). This study
found that damping the oscillation does not stop the losses: what loses data
is two nodes dropping the same range at once, each on stale information.
Announcing first and re-checking after a wait closes that race. The first
version of the rule (V3, a lowest-ID tie-break) turned out to fail a
staggered cascade once views were genuinely stale; V6 is the version that
passed every check for safety, progress and concurrency. The whole story,
with the earlier studies and their numbers, is in
[docs/history.md](docs/history.md).

---

Research directed by Ceri John (topeuph-ai); design, implementation and
analysis with AI assistance (Claude, Anthropic); all results human-reviewed.
Apache-2.0. Citation: [CITATION.cff](CITATION.cff). This work began on the
[ValiChord repository's research branch](https://github.com/ValiChord/ValiChord/tree/research/dht-arc-sharding-sim/research/arc_sim);
this repository is its home since 13 July 2026.
