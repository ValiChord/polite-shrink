# Fly against V6 at comparable storage

100 seeds per cell (from 920000), N = 200, storm at t = 1500, Fly P0 = 0.125. Storage is measured at t = 1499, just before the storm. 'lost at storm tick' = runs whose loss began on the storm tick itself (every holder died at once), which no ordering rule can prevent.

| scenario | rule | R | stored before storm | mean copies | runs losing data | 95% CI | lost at storm tick | time below R | sync |
|---|---|---|---|---|---|---|---|---|---|
| storm30 | **V6** | 4 | 13,269 | 25.9 | 1/100 | 0–5% | 1 | 3 | 5,675 |
| storm30 | **V6** | 5 | 13,704 | 26.8 | 1/100 | 0–5% | 1 | 3 | 6,499 |
| storm30 | **Fly** | 5 | 4,259 | 8.3 | 0/100 | 0–4% | 0 | 10 | 4,797 |
| storm30 | **Fly** | 6 | 5,096 | 10.0 | 0/100 | 0–4% | 0 | 11 | 5,985 |
| storm40 | **V6** | 4 | 13,269 | 25.9 | 2/100 | 0–7% | 2 | 5 | 5,564 |
| storm40 | **V6** | 5 | 13,704 | 26.8 | 0/100 | 0–4% | 0 | 5 | 5,982 |
| storm40 | **Fly** | 5 | 4,259 | 8.3 | 6/100 | 2–13% | 6 | 16 | 5,403 |
| storm40 | **Fly** | 6 | 5,096 | 10.0 | 2/100 | 0–7% | 2 | 18 | 6,726 |
