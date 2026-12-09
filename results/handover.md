# Handover against the pile-up (N = 200, ring 512, clamp 2; 40% killed at t = 2500; 150 seeds per arm)

| arm | stored before kill | busiest 10% hold | copied before kill | copied after | runs losing data (at kill tick) | sector-ticks below 5 (mean) | ticks until none below 5 (median) | handover / successor grows before kill (mean) | announces before kill (mean) |
|---|---|---|---|---|---|---|---|---|---|
| V6+V4 R5 | 4,019 | 93% | 14,931 | 6,286 | 1/150 (1) | 13,068 | 55 | 0.0 | 2,343 |
| V6+V4+HO R5 | 4,039 | 92% | 14,825 | 7,216 | 1/150 (1) | 12,711 | 54 | 16.2 | 2,343 |
| V6+V4 real-only R5 | 2,819 | 30% | 0 | 4,258 | 40/150 (40) | 16,452 | 52 | 0.0 | 1,275 |
| V6+V4+successor R5 | 2,819 | 30% | 9 | 4,298 | 41/150 (41) | 16,405 | 52 | 1.5 | 1,275 |
| V7+V4 R5 | 2,944 | 39% | 443 | 1,403 | 27/150 (27) | 41,054 | 189 | 0.0 | 1,366 |
| V6+V4 real-only R6 | 3,320 | 30% | 0 | 5,313 | 18/150 (18) | 12,039 | 48 | 0.0 | 1,237 |
| V7+V4 R6 | 3,459 | 39% | 447 | 1,627 | 12/150 (12) | 28,760 | 148 | 0.0 | 1,325 |
| V6+V4 real-only R7 | 3,822 | 31% | 0 | 6,396 | 6/150 (6) | 8,280 | 45 | 0.0 | 1,206 |
| V7+V4 R7 | 3,980 | 40% | 550 | 1,806 | 2/150 (2) | 18,866 | 98 | 0.0 | 1,309 |

## What this shows (9 December 2026)

- **The handover (HO) has nothing to act on.** Wide nodes are not stuck: the
  half a full-arc node would drop has 8-9 other copies. They shrink, then
  grow back. In the calm period (t 1500-2500, 4 seeds) every one of 1,356
  ordinary grows was triggered by announced leavers alone (the range was
  never short on declared copies). That precautionary growth feeds the pile-up.
- **Real-only growth** (announced leavers no longer count as gone for growing;
  the leaver's own re-check unchanged) removes the pile-up: busiest 10% hold
  30% (V6+V4: 93%, V7+V4: 39-40%), and nothing is copied before the kill.
  The named successor (TCAS pairing) adds nothing: about 1.5 per run.
- **Data loss follows storage, whatever the rule.** Every loss began at the
  kill tick. Loss against stored copies lies on one curve for real-only and
  V7+V4: V7 2,944/27, 3,459/12, 3,980/2; real-only 2,819/40, 3,320/18,
  3,822/6; V6+V4 4,019/1. Real-only R7 vs V6+V4 R5: 6 vs 1 (Fisher p = 0.12);
  vs V7+V4 R7: 6 vs 2 (p = 0.28), at 4-5% less storage.
- **Recovery is faster with real-only.** At R7: sector-ticks below 5 after the
  kill 8,280 (V7+V4 R7 18,866; V6+V4 R5 13,068); median ticks until none
  below 5: 45 (V7 98; V6 55). It copies more after the kill than V7
  (6,396 vs 1,806), about as much as V6+V4.
- **Not tested here:** churn, late death detection, partitions, message loss.
  Precautionary growth may matter when a death and a leave coincide; those
  scenarios must be run before this is recommended. The Rust code grows the
  same way (controller.rs grow_view); its debug log labels the cause.
