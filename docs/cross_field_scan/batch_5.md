# Batch 5 (MSC 58, 60, 62, 65, 68, 70, 74, 76, 78, 80)

- 58 global analysis: nothing.
- 62 statistics: nothing.
- 65 numerical analysis: nothing new (asynchronous iteration is already known).
- 68 theoretical CS: nothing I would bet on. Ski rental (Karlin et al. 1990) fits "when to start compensating" only loosely.
- 70, 74, 76, 78, 80 (mechanics, fluids, optics, thermodynamics): nothing.
- 60: three candidates below. I found nothing proven on k-out-of-n repairable availability with delayed repair detection, or on hysteresis in alternating renewal processes, beyond what is known. Particle systems with threshold departures (zero-range, misanthrope, sandpile) match only loosely, so I left them out.

## Candidate 1 (branch 60, queueing): stale information makes controllers herd

- Result: Mitzenmacher, "How useful is old information?" (SPAA 1998 / IEEE TPDS 2001). Citation details are from memory. Dahlin 1999/2000 on interpreting stale load information is related.
- Model: n servers, jobs choose a server from a load board that is refreshed only every T (or at random ages).
- Result: when T is large compared with the service time, "join the least loaded" does worse than random choice. Everyone herds onto the same apparently empty servers.
- Fix: look at only d = 2 random servers. This stays better than random at every staleness, and the best d falls as staleness rises. Also, if each job knows the age of the board, it can discount accordingly.
- Fingerprint: F1 and F5, with F2 as a special case.
- Mapping: a "server" is a cell. A "job" is a player deciding whether to leave. The stale board is the L-step-old view. Herding is the "R+1 copies, so both leave" failure, and the oscillation of F5 is the same effect.
- Prediction, the rule change to test:
  - Rule: a player that sees surplus s = (copies - R) > 0 leaves with probability min(1, s / (number of holders who see the surplus)). The current rule is "leave if s > 0".
  - Alternative: each player samples only d = 2 cells to decide about, instead of acting on the full picture.
  - Expected effect: the rate of drops of coverage by 2 or more falls sharply once L exceeds the mean time between player actions.
  - Cost: the time spent below R changes little, but copying falls because oscillation is damped.
  - Test: sweep L. The deterministic rule should cross over from better than random to worse than random near L of about 1 / (per-cell action rate), as in the paper.
- Strongest reason it might be false: Mitzenmacher's jobs are destroyed on service, so load self-corrects. Here a bad leave is an irreversible loss until someone re-adds. That asymmetry (loss is cheap to cause, expensive to repair) may make randomised leaving too slow or too lossy.

## Candidate 2 (branch 60, random covering): cost of uncoordinated layouts

- Result: random arcs covering a circle with multiplicity R. Stevens 1939 (R=1 exact); Flatto and Konheim 1962; Shepp 1972 (Israel J. Math, "Covering the circle with random arcs"); Siegel 1978; Janson 1986 (Acta Math). The Newman-Shepp double dixie cup (1960) gives the R-fold coupon version. Exact citations from memory.
- Result: with arcs placed independently and uniformly at random, the total length needed so that no cell is uncovered, w.h.p., is about S(ln S + (R-1) ln ln S + c). A coordinated cover needs only R·S.
- Fingerprint: F1, and F3 through the same Poisson clumping calculation.
- Mapping: players are arcs. Homes are random. A player who has "forgotten" the coordinated layout, because its view is stale, behaves like an independent random arc.
- Prediction:
  - Quantity: with N players of equal block size b and uniform random homes, the expected number of cells with coverage below R is about S·P(Poisson(Nb/S) < R).
  - Consequence: total storage Nb has to grow like S·ln S, a log factor above R·S, to get zero holes without coordination.
  - Test: simulate with stale views and compare the measured storage with S(ln S + (R-1) ln ln S). If the simulator's "vanish, then halve/double" rule needs more storage than this to avoid zero-coverage events, the loss is coming from staleness, not from the layout. The gap is the price of staleness.
- Strongest reason it might be false: home cells of real players are not uniform or independent, and aligned dyadic blocks are not free arcs. Also, since players adapt, the process is not a static random cover. This gives a baseline, not a theorem about the adaptive rule.

## Candidate 3 (branch 60, reliability and queueing): F4 as an infinite-server queue

- Result: Little's law (Little 1961) and M/G/infinity insensitivity (Palm, Sevastyanov). The number of busy servers in an M/G/infinity queue is Poisson with mean lambda·E[S], whatever the shape of the service-time distribution.
- Fingerprint: F4.
- Mapping: each time a player's off-spell exceeds F, one compensation copy is "arrived". It stays until the player returns and a further D passes. The number of live compensation copies is the number in the system.
- Formulas: arrival rate per player = r·exp(-F/T), where r is the on-to-off rate and exponential off-spells are assumed. Mean stay is T + D (memorylessness makes the excess over F equal to T). So the mean extra copies are N·r·exp(-F/T)·(T + D). For large N the count is close to Poisson.
- Prediction:
  - Replace the fixed D by a random D with the same mean. Storage mean and tail stay the same (insensitivity).
  - Halving F cuts the extra-copy mean by only about a factor exp(-F/(2T)) in the trigger rate, but raises copying churn proportionally.
  - Because off-spells are memoryless, waiting F gives no information about how long the player will stay away. F is pure thinning of triggers, not prediction. So availability as a function of F is predicted exactly from the two-state chain.
  - Test: the measured mean and variance of live compensation copies should match the Poisson formula within sampling error.
- Strongest reason it might be false: this is mostly Little's law, which they may consider trivial. It is a check on the simulator, not a new idea. Also, compensation arrivals are not independent of availability (copies are made where holders are scarce), and real off-spells are probably heavy-tailed, not exponential.
