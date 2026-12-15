# Exploiter league, step 1: cost of one evaluation

TriSim, late24 scenario (30% killed at t = 2500, deaths seen 24 ticks late), one seed. Warm-up = ticks 0-2500; evaluation = the 1,500 ticks after the event, run from a copy of the warmed simulator. One process on the study PC.

| N | rule | warm-up (s) | copy (s) | evaluation (s) |
|---|---|---|---|---|
| 200 | V6+V4 R5 | 5.7 | 0.01 | 3.0 |
| 200 | V7+V4 R7 | 5.2 | 0.00 | 2.5 |
| 200 | V6r+V4 R7 | 5.3 | 0.00 | 2.6 |
| 100 | V6+V4 R5 | 2.9 | 0.00 | 1.5 |
| 100 | V7+V4 R7 | 2.4 | 0.00 | 1.1 |
| 100 | V6r+V4 R7 | 2.6 | 0.00 | 1.2 |
