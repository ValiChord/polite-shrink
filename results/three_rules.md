# Three rules, four scenarios (N = 200, ring 512, clamp 2; 48 seeds per cell; same worlds for every rule)

| scenario | rule | runs losing data | sector-ticks with no copy | sector-ticks below 5 | ticks until none below 5, after the last event (median; never) | stored before event / peak / end | copied after event | announces / cancels | unreachable in split |
|---|---|---|---|---|---|---|---|---|---|
| churn | V6+V4 R5 | 0/48 | 0.0 | 15,967 | 2463; 3 | 4,770 / 5,516 / 3,421 | 14,739 | 1,112 / 155 | - |
| churn | V7+V4 R7 | 0/48 | 0.0 | 1,569 | 273; 1 | 4,009 / 4,616 / 3,936 | 5,387 | 307 / 38 | - |
| churn | real-only R7 | 0/48 | 0.0 | 1 | 0; 0 | 3,815 / 7,159 / 4,148 | 12,176 | 1,055 / 196 | - |
| late24 | V6+V4 R5 | 1/48 | 281.2 | 14,489 | 71; 0 | 3,954 / 4,544 / 3,349 | 6,793 | 374 / 51 | - |
| late24 | V7+V4 R7 | 0/48 | 0.0 | 14,396 | 119; 0 | 3,959 / 4,124 / 3,924 | 1,441 | 68 / 8 | - |
| late24 | real-only R7 | 0/48 | 0.0 | 7,658 | 66; 0 | 3,815 / 7,987 / 3,956 | 5,312 | 402 / 90 | - |
| late96 | V6+V4 R5 | 3/48 | 642.9 | 32,164 | 145; 0 | 3,954 / 4,544 / 3,187 | 5,757 | 351 / 41 | - |
| late96 | V7+V4 R7 | 0/48 | 0.0 | 23,753 | 191; 0 | 3,959 / 4,124 / 3,924 | 1,441 | 68 / 8 | - |
| late96 | real-only R7 | 0/48 | 0.0 | 17,808 | 138; 0 | 3,815 / 7,987 / 3,957 | 5,312 | 402 / 90 | - |
| split5050 | V6+V4 R5 | 0/48 | 0.0 | 0 | 0; 0 | 3,954 / 8,740 / 4,166 | 14,888 | 882 / 110 | 349 |
| split5050 | V7+V4 R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,959 / 8,269 / 4,229 | 4,922 | 594 / 132 | 83 |
| split5050 | real-only R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,815 / 17,604 / 4,112 | 13,789 | 1,064 / 225 | 145 |
| split9010 | V6+V4 R5 | 0/48 | 0.0 | 0 | 0; 0 | 3,954 / 8,673 / 3,875 | 15,497 | 677 / 102 | 12,801 |
| split9010 | V7+V4 R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,959 / 8,197 / 4,154 | 4,822 | 567 / 113 | 10,302 |
| split9010 | real-only R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,815 / 13,702 / 4,139 | 9,931 | 863 / 222 | 9,851 |
| flapping | V6+V4 R5 | 0/48 | 0.0 | 0 | 0; 0 | 3,954 / 9,443 / 3,992 | 20,738 | 1,258 / 140 | 388 |
| flapping | V7+V4 R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,959 / 8,674 / 4,289 | 9,479 | 858 / 184 | 83 |
| flapping | real-only R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,815 / 17,610 / 4,086 | 29,671 | 1,441 / 208 | 152 |
| loss10 | V6+V4 R5 | 0/48 | 0.0 | 8,123 | 46; 0 | 3,877 / 4,483 / 3,409 | 6,776 | 384 / 56 | - |
| loss10 | V7+V4 R7 | 0/48 | 0.0 | 10,824 | 95; 0 | 3,985 / 4,194 / 3,950 | 1,539 | 81 / 10 | - |
| loss10 | real-only R7 | 0/48 | 0.0 | 4,309 | 42; 0 | 3,814 / 8,026 / 3,956 | 5,352 | 405 / 89 | - |
| loss30 | V6+V4 R5 | 0/48 | 0.0 | 9,124 | 53; 0 | 3,956 / 4,379 / 3,319 | 5,734 | 331 / 43 | - |
| loss30 | V7+V4 R7 | 0/48 | 0.0 | 10,522 | 96; 0 | 3,985 / 4,169 / 3,947 | 1,470 | 76 / 10 | - |
| loss30 | real-only R7 | 0/48 | 0.0 | 4,324 | 42; 0 | 3,812 / 8,140 / 3,970 | 5,467 | 412 / 90 | - |

Churn has no last event (deaths continue to the end): its 'ticks until none below 5' is not meaningful. The message-loss model retries every tick, so 30% loss delays a message by under half a tick on average.

## Verdict (2026-12-09)

- No rule loses data in the splits, flapping, message loss or steady churn. The only losses were V6+V4 R5 when dead nodes' declarations stayed visible (late24 1/48, late96 3/48). Both R7 rules lost nothing (4/96 vs 0/96; Fisher p ~ 0.06, suggestive only). This fits the earlier finding that R5's concentrated layout gives rarer but bigger losses.
- Real-only R7 has the least time below 5 copies in every die-off and loss scenario (about half of V7+V4's) and recovers fastest (42-66 ticks vs 95-119). Under steady churn it almost never drops below 5 (1 sector-tick vs 1,569).
- Its cost is a herd answering real gaps: peak storage is about 2x V7+V4 after a die-off (~8,000 vs ~4,150) and in splits (17,600 vs 8,300). It copies 3-4x more than V7+V4 (flapping 29,671 vs 9,479). End storage settles back to the same level.
- V7+V4 R7 is the frugal one: fewest copies and lowest peaks everywhere, at the price of slower recovery.
- Fit to offer as a third candidate for networks that put recovery speed first and have disk and bandwidth headroom for roughly double storage during events.
