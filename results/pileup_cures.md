# Pile-up cures: lease and size tax (N = 200, ring 512, clamp 2; 40% killed at t = 2500; 150 seeds per arm)

| arm | stored before kill | busiest 10% hold | copied before kill | copied after | runs losing data (at kill tick) | sector-ticks below 5 (mean) | ticks until none below 5 (median) | handover / successor grows before kill (mean) | announces before kill (mean) |
|---|---|---|---|---|---|---|---|---|---|
| V6+V4+lease R5 | 3,901 | 92% | 13,066 | 5,484 | 2/150 (2) | 13,798 | 62 | 0.0 | 2,399 |
| V6+V4+lease R6 | 4,670 | 92% | 16,941 | 8,199 | 0/150 (0) | 9,808 | 52 | 0.0 | 2,513 |
| V6+V4+sizetax R5 | 3,505 | 70% | 19,636 | 5,751 | 3/150 (3) | 13,406 | 68 | 0.0 | 4,025 |
| V6+V4+sizetax R6 | 4,831 | 44% | 31,616 | 14,286 | 0/150 (0) | 4,785 | 49 | 0.0 | 4,474 |

Leases made / give-back tries before the kill (mean): V6+V4+lease R5: 518 / 177, V6+V4+lease R6: 624 / 212

## What this shows (9 December 2026; compare results/handover.md, same worlds)

- **Lease: no cure.** Leases end and copies are offered back (about 200 tries
  per run), but new leaving notices set off fresh precautionary grows; the
  busiest 10% still hold 92%. At R5 it is V6+V4 with 3% less storage and the
  same loss for that storage (2/150 at 3,901; V7+V4 R7 2/150 at 3,980).
- **Size tax: the one arm off the storage-loss curve.** R5 stores 3,505 and
  loses 3/150; V7+V4 R6 stores 3,459 and loses 12/150 (Fisher p = 0.03),
  real-only R6 3,320 / 18 (p = 0.001). It keeps part of the pile-up (busiest
  10% hold 70%), which fits the obstacle finding: a few near-full-arc nodes
  are spare copies of every range. The cost is churn: 4,025 announcements
  and 19,636 copied before the kill (V6+V4 R5: 2,343 and 14,931), and slower
  recovery (68 ticks; real-only R7 45).
- **Size tax R6** loses nothing (0/150) but stores 4,831 and copies twice
  what V6+V4 copies: no gain over V6+V4 R5.
- Untested lead: what protects against a random die-off may be how copies
  are spread across RANGES (how many sit at exactly R), not across nodes.
  The per-range copy count at the kill was not recorded here.
