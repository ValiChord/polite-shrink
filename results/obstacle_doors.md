# Obstacle doors (30 seeds per row; R = 5; ring 512; clamp 2; 40% killed at t = 2500; run to 4000)

Door: which decision the lane delay applies to. N = 100 rows marked * are from obstacle_lanes.jsonl (door 'both').

| N | rule | lanes | door | start-up settle (median; settled) | stored before kill | busiest 10% (before kill) | busiest 10% (end) | copied before kill | copied after | back at R (median) | runs losing data |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 50 | V6+V4 | 1 | - | 1556 (17/30) | 3,514 | 65% | 50% | 13,804 | 4,360 | 54 | 0 |
| 50 | V6+V4 | 4 | both | 937 (30/30) | 2,975 | 43% | 42% | 1,053 | 2,613 | 89 | 1 |
| 50 | V6+V4 | 4 | grow | 1076 (30/30) | 3,003 | 74% | 51% | 5,055 | 2,348 | 90 | 2 |
| 50 | V6+V4 | 4 | shrink | 1098 (30/30) | 3,041 | 58% | 51% | 3,132 | 3,149 | 52 | 0 |
| 50 | V7+V4 | 1 | - | 484 (30/30) | 2,835 | 27% | 34% | 250 | 1,249 | 127 | 2 |
| 100* | V6+V4 | 1 | - | 1417 (23/30) | 3,788 | 86% | 86% | 15,342 | 3,747 | 52 | 2 |
| 100* | V6+V4 | 2 | both | 1177 (30/30) | 3,153 | 75% | 78% | 4,324 | 3,838 | 79 | 1 |
| 100* | V6+V4 | 4 | both | 1056 (30/30) | 3,012 | 49% | 58% | 689 | 3,048 | 97 | 1 |
| 100 | V6+V4 | 4 | grow | 1165 (30/30) | 3,133 | 91% | 86% | 6,069 | 2,780 | 90 | 0 |
| 100 | V6+V4 | 4 | shrink | 1074 (30/30) | 3,225 | 64% | 70% | 2,886 | 5,459 | 52 | 2 |
| 100 | V6+V4 | 8 | both | 99 (30/30) | 3,151 | 49% | 50% | 361 | 2,347 | 96 | 1 |
| 100 | V6+V4 | 8 | grow | 1136 (30/30) | 3,063 | 89% | 87% | 4,867 | 1,855 | 100 | 1 |
| 100 | V6+V4 | 8 | shrink | 99 (30/30) | 3,532 | 54% | 67% | 995 | 4,153 | 47 | 1 |
| 100* | V7+V4 | 1 | - | 605 (30/30) | 2,890 | 33% | 47% | 303 | 1,301 | 166 | 3 |
| 200 | V6+V4 | 1 | - | 1313 (26/30) | 3,846 | 92% | 93% | 13,940 | 5,690 | 53 | 0 |
| 200 | V6+V4 | 4 | both | 1178 (30/30) | 3,090 | 60% | 73% | 936 | 3,276 | 98 | 4 |
| 200 | V6+V4 | 4 | grow | 1176 (30/30) | 3,305 | 92% | 95% | 6,928 | 3,617 | 78 | 0 |
| 200 | V6+V4 | 4 | shrink | 1190 (30/30) | 3,544 | 75% | 87% | 2,727 | 4,986 | 56 | 4 |
| 200 | V7+V4 | 1 | - | 771 (30/30) | 2,936 | 39% | 54% | 419 | 1,312 | 182 | 3 |

**Warning on the start-up column.** `settle_tick` reports the first 300 quiet
ticks, so with many lanes (slow shrinkers) it fires during the quiet before
shrinking starts: the "99" rows are an artifact, and the other lane rows
read early too. Re-measured in startup_recheck.md (N = 100, 10 seeds, start
counted only once the mean block level is within 0.25 of its pre-kill
value): no lanes 1747 (5/10 settled), 4 lanes both 1519, grow 1524, shrink
1744 (8/10), 8 lanes both 2086 (6/10), grow 1370, shrink 2108 (6/10), V7+V4
814. Lanes do not make start-up much faster; the gains are in copying,
storage and spread.
