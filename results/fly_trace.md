# Where the re-fetching comes from: V6 against the fly rule

12 seeds per cell (from 920000), N = 200, 3000 ticks. Means per run. Grows are classified from the grower's own view when it starts: *real* = declared copies below R; *intent* = declared copies at least R, below R only after subtracting announced vacates; *clamp* = small-network clamp.

| scenario | rule | sync total | sync by t=300 | real grows (sectors) | intent grows (sectors) | clamp (sectors) | announces | cancels | WAIT ticks | mean pending intents | sectors under 2+ intents | level t=300 | level end |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| activation | **V6** | 7,487 | 0 | 0 (0) | 347 (7,487) | 0 | 1,973 | 45 | 29 | 32.8 | 144.1 | 7.73 | 1.24 |
| activation | **V6+HEAR** | 3,882 | 0 | 0 (0) | 208 (3,882) | 0 | 1,754 | 43 | 95 | 29.2 | 108.2 | 7.71 | 1.45 |
| activation | **V6+RISE** | 0 | 0 | 0 (0) | 0 (0) | 0 | 1,362 | 0 | 0 | 22.6 | 173.6 | 8.38 | 2.49 |
| activation | **Fly** | 2,583 | 0 | 0 (0) | 52 (2,583) | 0 | 1,619 | 14 | 0 | 27.0 | 144.8 | 8.21 | 1.25 |
| storm | **V6** | 6,435 | 0 | 0 (0) | 330 (6,435) | 0 | 1,864 | 38 | 36 | 30.9 | 137.5 | 7.73 | 1.50 |
| storm | **V6+HEAR** | 6,045 | 0 | 108 (2,283) | 181 (3,762) | 0 | 1,914 | 42 | 91 | 31.9 | 112.0 | 7.71 | 0.78 |
| storm | **V6+RISE** | 358 | 0 | 0 (0) | 9 (358) | 0 | 1,265 | 1 | 0 | 21.0 | 165.8 | 8.38 | 2.10 |
| storm | **Fly** | 4,879 | 0 | 60 (2,096) | 83 (2,783) | 0 | 1,717 | 17 | 0 | 28.5 | 149.3 | 8.21 | 0.78 |
| flashcrowd | **V6** | 7,947 | 0 | 0 (0) | 534 (7,947) | 0 | 2,159 | 50 | 36 | 35.8 | 142.7 | 7.73 | 0.96 |
| flashcrowd | **V6+HEAR** | 4,118 | 0 | 0 (0) | 279 (4,118) | 0 | 1,833 | 47 | 95 | 30.5 | 108.9 | 7.71 | 0.98 |
| flashcrowd | **V6+RISE** | 0 | 0 | 0 (0) | 0 (0) | 0 | 1,362 | 0 | 0 | 22.6 | 173.6 | 8.38 | 1.56 |
| flashcrowd | **Fly** | 2,651 | 0 | 0 (0) | 64 (2,651) | 0 | 1,632 | 15 | 0 | 27.2 | 145.4 | 8.21 | 0.79 |
| churn | **V6** | 6,594 | 0 | 54 (594) | 310 (6,000) | 0 | 1,839 | 29 | 34 | 30.5 | 133.1 | 7.73 | 0.69 |
| churn | **V6+HEAR** | 6,587 | 0 | 232 (2,854) | 136 (3,733) | 0 | 1,914 | 36 | 68 | 31.8 | 107.2 | 7.71 | 0.75 |
| churn | **V6+RISE** | 1,738 | 0 | 12 (901) | 48 (837) | 0 | 1,272 | 6 | 7 | 21.0 | 166.3 | 8.38 | 1.12 |
| churn | **Fly** | 5,532 | 0 | 132 (2,674) | 95 (2,859) | 0 | 1,745 | 15 | 0 | 28.9 | 146.9 | 8.21 | 0.62 |
