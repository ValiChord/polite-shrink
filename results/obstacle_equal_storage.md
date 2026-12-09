# Obstacle lanes at equal storage (N = 200, V6+V4, 40% killed at t = 2500, 150 seeds)

| R | lanes | door | stored before kill | busiest 10% | copied before kill | copied after | back at R (median) | runs losing data | at kill |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 1 | - | 3,846 (30 seeds) | 92% | 13,940 | 5,690 | 53 | 1/150 | - |
| 6 | 4 | both | 3,679 | 61% | 1,433 | 3,837 | 94 | 3/150 | 3 |

Stored before the kill with lanes at R = 6: mean 3,679, median 3,605, sd 240
(4% below no lanes at R = 5). Losses 3/150 vs 1/150: not distinguishable at
this sample (Fisher exact, two-sided, p about 0.62), but 150 seeds cannot
rule out lanes being up to several times worse either. "Back at R" means
back to 6 copies in the lanes row and 5 in the baseline, so the recovery
times are not like for like. Shrink-door lanes at R = 6 were not run: seed 0
stored 4,933, about 28% more than the baseline.
