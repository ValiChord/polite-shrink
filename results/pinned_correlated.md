# Pinned nodes under correlated failures

40 seeds (from 920000), N = 200, layout at t = 1499 in the storm40 world, 2000 failure draws per layout. 'chance' = chance the failure loses any data; 'size' = sectors lost (of 512) when it does. Provider failures: P = 10 providers with 4 down, or P = 5 with 2 down (about 40% of nodes either way). Ordinary nodes sit on random providers.

| rule | R | pinned | placed | stored | random 40%: chance / size | 10 providers, 4 down: chance / size | 5 providers, 2 down: chance / size |
|---|---|---|---|---|---|---|---|
| V6+alongside | 5 | 0 | - | 4,324 | 1.0% / 121 | 1.1% / 126 | 1.0% / 124 |
| V7 | 8 | 0 | - | 4,481 | 1.1% / 14 | 1.4% / 14 | 1.4% / 14 |
| V7 | 5 | 0 | - | 2,894 | 23.9% / 13 | 24.8% / 13 | 24.8% / 13 |
| V7 | 5 | 4 | random | 2,934 | 2.5% / 116 | 2.6% / 123 | 2.5% / 123 |
| V7 | 5 | 4 | together | 2,934 | 2.5% / 116 | 40.2% / 122 | 40.0% / 122 |
| V7 | 5 | 4 | spread | 2,934 | 2.5% / 116 | 0.5% / 123 | 0.0% / 0 |
| V7 | 5 | 6 | random | 3,266 | 0.4% / 406 | 0.4% / 408 | 0.4% / 409 |
| V7 | 5 | 6 | together | 3,266 | 0.4% / 406 | 40.2% / 408 | 40.0% / 408 |
| V7 | 5 | 6 | spread | 3,266 | 0.4% / 406 | 0.0% / 0 | 0.0% / 0 |
| V7 | 5 | 10 | random | 5,310 | 0.0% / 405 | 0.0% / 408 | 0.0% / 414 |
| V7 | 5 | 10 | together | 5,310 | 0.0% / 405 | 40.2% / 410 | 40.0% / 410 |
| V7 | 5 | 10 | spread | 5,310 | 0.0% / 405 | 0.0% / 0 | 0.0% / 0 |
