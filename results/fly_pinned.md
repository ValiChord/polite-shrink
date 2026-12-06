# V7 with pinned full-copy nodes

40 seeds (from 920000), N = 200, storm40 world; pinned nodes are ids 0..k-1 (start full, never shrink) and die at random like the rest. Risk = chance a random die-off of that size loses data (2000 draws per layout, t = 1499).

| rule | R | pinned | stored | busiest 10% hold | median other node | groups | risk 30% | risk 40% | risk 50% | re-fetch | storm40 runs lost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V7 | 5 | 0 | 2,894 | 34% | 11 | 44 | 6.2% | 23.8% | 55.7% | 1,508 | 8/40 |
| V7 | 5 | 2 | 2,889 | 57% | 8 | 49 | 5.2% | 13.9% | 24.2% | 1,282 | 6/40 |
| V7 | 5 | 3 | 2,905 | 68% | 5 | 52 | 2.4% | 6.3% | 12.2% | 1,122 | 2/40 |
| V7 | 5 | 4 | 2,934 | 80% | 5 | 56 | 0.7% | 2.4% | 6.1% | 1,048 | 0/40 |
| V7 | 5 | 6 | 3,266 | 94% | 4 | 1 | 0.1% | 0.4% | 1.5% | 591 | 0/40 |
| V7 | 6 | 0 | 3,432 | 36% | 12 | 42 | 1.6% | 9.0% | 29.6% | 1,839 | 3/40 |
| V7 | 6 | 2 | 3,403 | 51% | 10 | 45 | 1.7% | 8.2% | 20.7% | 1,618 | 2/40 |
| V7 | 6 | 3 | 3,399 | 63% | 8 | 49 | 1.5% | 5.4% | 11.9% | 1,398 | 2/40 |
| V6+alongside | 5 | 0 | 4,324 | 90% | 1 | 3 | 0.2% | 1.0% | 3.1% | 13,862 | 0/40 |
