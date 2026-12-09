# Per-range test: what protects against a random 40% die-off (N = 200; layout at t = 2499; 50 worlds per arm; 4000 random kills per world)

| arm | stored | busiest 10% hold | sectors at <=5 / <=6 / <=7 copies (of 512) | lowest count | chance a 40% kill loses data (mean) | expected sectors lost | sectors lost when a loss happens (mean) |
|---|---|---|---|---|---|---|---|
| V6+V4 R5 | 3,976 | 93% | 62 / 261 / 325 | 5.3 | 1.0% | 1.428 | 157.3 |
| real-only R5 | 2,819 | 29% | 271 / 495 / 511 | 5.0 | 27.9% | 3.408 | 12.2 |
| real-only R6 | 3,318 | 30% | 0 / 282 / 497 | 6.0 | 11.3% | 1.335 | 11.7 |
| real-only R7 | 3,816 | 31% | 0 / 0 / 294 | 7.0 | 4.3% | 0.519 | 11.9 |
| V7+V4 R5 | 2,941 | 38% | 174 / 474 / 508 | 5.0 | 20.6% | 2.790 | 13.8 |
| V7+V4 R6 | 3,467 | 41% | 0 / 160 / 472 | 6.0 | 7.8% | 1.038 | 14.1 |
| V7+V4 R7 | 3,963 | 39% | 0 / 0 / 171 | 7.0 | 3.0% | 0.405 | 13.4 |
| size tax R5 | 3,428 | 72% | 64 / 293 / 406 | 5.0 | 4.8% | 1.632 | 39.1 |
| size tax R6 | 4,821 | 46% | 0 / 12 / 89 | 6.4 | 1.4% | 0.232 | 16.5 |
| lease R5 | 3,744 | 92% | 71 / 292 / 371 | 5.2 | 1.3% | 1.610 | 150.5 |
| lease R6 | 4,710 | 92% | 0 / 58 / 247 | 6.2 | 0.4% | 0.514 | 129.9 |

Rank correlation with the chance of loss, every world (550):

- data stored: rho -0.79
- busiest 10% share: rho -0.76
- sectors at 5 or fewer copies: rho +0.43
- sectors at 6 or fewer: rho +0.57
- expected sectors lost (per-range spread): rho +0.64

With storage held fixed (residual of log chance after a fit on log storage), rank correlation with:

- busiest 10% share: rho -0.72
- sectors at 5 or fewer copies: rho -0.07
- sectors at 6 or fewer: rho +0.08
- expected sectors lost: rho +0.04

## What this shows (9 December 2026)

- **The hypothesis that per-range spread decides it is wrong.** With storage
  held fixed, how many sectors sit at 5, 6 or 7 copies predicts nothing
  (rho -0.07 to +0.08). Concentration across nodes does (rho -0.72).
- **The pile-up does not protect data on average; it bunches losses.**
  V6+V4 R5 and V7+V4 R7 store the same (3,976 vs 3,963). V6+V4 loses data in
  1.0% of random 40% kills against 3.0%, but loses 157 sectors when it does
  against 13, so 3.5x more sectors in expectation (1.43 vs 0.41). Lease
  (pile-up kept) behaves like V6+V4; real-only and V7 like each other.
- This is the copyset trade-off (Cidon et al., "Copysets: Reducing the
  Frequency of Data Loss in Cloud Storage", USENIX ATC 2013, verified on
  usenix.org): fewer distinct holder sets make loss rarer but larger. V6+V4
  reaches it by accident, through a few near-full-arc nodes shared by most
  sectors' holder sets.
- The Monte Carlo agrees with the single real kills in handover.py (e.g.
  real-only R6 11.3% vs 18/150; V7+V4 R6 7.8% vs 12/150; V6+V4 R5 1.0% vs
  1/150), so the earlier "loss follows storage" reading holds for the
  chance of loss; the amount lost is a separate axis.
- Open choice, not a result: which to minimise, how often data is lost or
  how much. Copysets would get rare loss on purpose, without giant nodes.
