# Three rules, four scenarios (N = 200, ring 512, clamp 2; 48 seeds per cell; same worlds for every rule)

| scenario | rule | runs losing data | sector-ticks with no copy | sector-ticks below 5 | ticks until none below 5, after the last event (median; never) | stored before event / peak / end | copied after event | announces / cancels | unreachable in split |
|---|---|---|---|---|---|---|---|---|---|
| churn | V6+V4 R5 | 0/48 | 0.0 | 15,967 | 2463; 3 | 4,770 / 5,516 / 3,421 | 14,739 | 1,112 / 155 | - |
| churn | V7+V4 R7 | 0/48 | 0.0 | 1,569 | 273; 1 | 4,009 / 4,616 / 3,936 | 5,387 | 307 / 38 | - |
| churn | real-only R7 | 0/48 | 0.0 | 1 | 0; 0 | 3,815 / 7,159 / 4,148 | 12,176 | 1,055 / 196 | - |
| churn | V7r+V4 R7 | 0/48 | 0.0 | 1,257 | 817; 1 | 3,815 / 4,583 / 3,928 | 5,652 | 326 / 38 | - |
| late24 | V6+V4 R5 | 1/48 | 281.2 | 14,489 | 71; 0 | 3,954 / 4,544 / 3,349 | 6,793 | 374 / 51 | - |
| late24 | V7+V4 R7 | 0/48 | 0.0 | 14,396 | 119; 0 | 3,959 / 4,124 / 3,924 | 1,441 | 68 / 8 | - |
| late24 | real-only R7 | 0/48 | 0.0 | 7,658 | 66; 0 | 3,815 / 7,987 / 3,956 | 5,312 | 402 / 90 | - |
| late24 | V7r+V4 R7 | 0/48 | 0.0 | 15,375 | 119; 0 | 3,815 / 4,078 / 3,903 | 1,456 | 65 / 8 | - |
| late96 | V6+V4 R5 | 3/48 | 642.9 | 32,164 | 145; 0 | 3,954 / 4,544 / 3,187 | 5,757 | 351 / 41 | - |
| late96 | V7+V4 R7 | 0/48 | 0.0 | 23,753 | 191; 0 | 3,959 / 4,124 / 3,924 | 1,441 | 68 / 8 | - |
| late96 | real-only R7 | 0/48 | 0.0 | 17,808 | 138; 0 | 3,815 / 7,987 / 3,957 | 5,312 | 402 / 90 | - |
| late96 | V7r+V4 R7 | 0/48 | 0.0 | 25,526 | 191; 0 | 3,815 / 4,078 / 3,903 | 1,456 | 65 / 8 | - |
| split5050 | V6+V4 R5 | 0/48 | 0.0 | 0 | 0; 0 | 3,954 / 8,740 / 4,166 | 14,888 | 882 / 110 | 349 |
| split5050 | V7+V4 R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,959 / 8,269 / 4,229 | 4,922 | 594 / 132 | 83 |
| split5050 | real-only R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,815 / 17,604 / 4,112 | 13,789 | 1,064 / 225 | 145 |
| split5050 | V7r+V4 R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,815 / 8,201 / 4,065 | 4,589 | 616 / 138 | 145 |
| split9010 | V6+V4 R5 | 0/48 | 0.0 | 0 | 0; 0 | 3,954 / 8,673 / 3,875 | 15,497 | 677 / 102 | 12,801 |
| split9010 | V7+V4 R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,959 / 8,197 / 4,154 | 4,822 | 567 / 113 | 10,302 |
| split9010 | real-only R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,815 / 13,702 / 4,139 | 9,931 | 863 / 222 | 9,851 |
| split9010 | V7r+V4 R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,815 / 8,105 / 4,075 | 4,455 | 573 / 111 | 9,884 |
| flapping | V6+V4 R5 | 0/48 | 0.0 | 0 | 0; 0 | 3,954 / 9,443 / 3,992 | 20,738 | 1,258 / 140 | 388 |
| flapping | V7+V4 R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,959 / 8,674 / 4,289 | 9,479 | 858 / 184 | 83 |
| flapping | real-only R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,815 / 17,610 / 4,086 | 29,671 | 1,441 / 208 | 152 |
| flapping | V7r+V4 R7 | 0/48 | 0.0 | 0 | 0; 0 | 3,815 / 8,552 / 4,263 | 9,134 | 977 / 222 | 145 |
| loss10 | V6+V4 R5 | 0/48 | 0.0 | 8,123 | 46; 0 | 3,877 / 4,483 / 3,409 | 6,776 | 384 / 56 | - |
| loss10 | V7+V4 R7 | 0/48 | 0.0 | 10,824 | 95; 0 | 3,985 / 4,194 / 3,950 | 1,539 | 81 / 10 | - |
| loss10 | real-only R7 | 0/48 | 0.0 | 4,309 | 42; 0 | 3,814 / 8,026 / 3,956 | 5,352 | 405 / 89 | - |
| loss10 | V7r+V4 R7 | 0/48 | 0.0 | 12,135 | 95; 0 | 3,814 / 4,104 / 3,908 | 1,479 | 67 / 8 | - |
| loss30 | V6+V4 R5 | 0/48 | 0.0 | 9,124 | 53; 0 | 3,956 / 4,379 / 3,319 | 5,734 | 331 / 43 | - |
| loss30 | V7+V4 R7 | 0/48 | 0.0 | 10,522 | 96; 0 | 3,985 / 4,169 / 3,947 | 1,470 | 76 / 10 | - |
| loss30 | real-only R7 | 0/48 | 0.0 | 4,324 | 42; 0 | 3,812 / 8,140 / 3,970 | 5,467 | 412 / 90 | - |
| loss30 | V7r+V4 R7 | 0/48 | 0.0 | 12,195 | 95; 0 | 3,812 / 4,092 / 3,900 | 1,454 | 61 / 7 | - |

Churn has no last event (deaths continue to the end): its 'ticks until none below 5' is not meaningful. The message-loss model retries every tick, so 30% loss delays a message by under half a tick on average.

## Verdict on V7r+V4 (2026-12-10)

V7r+V4 (V7+V4 with real-only growth) behaves almost exactly like V7+V4. It stores about 4% less before an event (3,815 vs 3,959), and its peaks and copying are about the same or slightly lower. It spends 6-15% more time below 5 copies after a die-off, and recovers in the same number of ticks. Under steady churn it is a little better (1,257 vs 1,569 sector-ticks below 5). No data was lost.

V7's turn-taking does tame real-only's stampede: peaks are ~8,200 in splits, against 17,600 for real-only V6. But it also removes real-only's speed. The fast recovery of real-only V6 comes from the stampede itself: many nodes refill a gap at once. That is the trade-off, and no rule tested here gets both.

V7r+V4 is therefore not a distinct fourth candidate. At most it is a small storage saving within V7+V4.
