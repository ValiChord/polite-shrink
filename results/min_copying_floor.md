# Minimum copying under churn: how close are the rules to the floor? (20 Dec 2026)

Paper calculation against the real-code churn runs (50 nodes, 600 s,
Holochain-style publishing; logs k2_churn_spare.log and k2_churn_v7.log).
A node's share is about 512 x R / 50 sectors: about 51 at R = 5, 61 at R = 6.

Two floors, depending on what counts as a lost copy:

- **Eager floor** (an asleep node's copies count as gone, so R copies must
  stay *online*): every departure must be refilled, so copying >= departures
  x share. For about 210 departures that is about 10.9k sectors at R = 5 and
  about 12.9k at R = 6.
- **Lazy floor** (an asleep node's copies still count, so only permanent
  departures need refilling): copying >= permanent departures x share =
  2-8 x 61, about 120-490 sectors.

Measured (copied sectors, seeds 1111-5555):

| rule | copied | vs eager floor | vs lazy floor |
|---|---|---|---|
| V6+V4, R = 5 | 20.3k-33.9k | 2-3x above | 60-200x |
| V7+V4, R = 5 | 10.9k-14.9k | about at it | 30-90x |
| V6r+V4, R = 6 | 9.5k-13.2k | about at it (slightly below, because it lets sectors dip below R for a while) | 25-80x |
| V7+V4, R = 6 | 11.6k-17.0k | about at it | 30-100x |

Storage: the floor is R x 512 (3,072 at R = 6), but mean storage during churn
was about 7.2k for V6r+V4, about 2.3x the floor, because returning nodes keep
their old arcs while the replacements also hold them.

Conclusions:
1. Under the eager reading, V6r+V4 is already at the information floor.
   Tuning can't cut its copying much; only V6+V4 has slack (2-3x).
2. The big remaining gap is a *policy* choice, not a rule bug: whether a
   sleeping node's copy counts. Counting it (lazy repair, as Carbonite /
   Total Recall do) could cut copying 25-80x, at the price of sectors
   having fewer than R *online* holders while nodes sleep.
3. Storage overshoot during churn (about 2.3x the floor) is the largest storage
   lever that leaves R unchanged: drop surplus copies faster when nodes return.
4. Fewer copies for the same safety needs a different representation:
   erasure coding (k data + m parity pieces, any k rebuild). Its optimal
   storage-versus-repair-traffic trade-off is an information-flow (cut-set)
   lower bound: Dimakis et al., "Network coding for distributed storage
   systems", IEEE Trans. Inf. Theory 2010. That is the same shape as the ATG
   engine. Catch for Holochain: holders also validate and witness ops, which
   needs whole ops, not fragments.
