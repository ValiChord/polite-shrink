# Wide search, batch 2: chemistry and materials

All citations are from memory and UNVERIFIED (no web search used). Nothing here
is a firm match. Best material: U1 (C1 gives a cheap null model, and it changes
what needs explaining) and the damping size for F5 (C3). U2 and U6 get a
framing only. U3 gets a measured observation, no law. U5 and U4 get nothing
solid. Numbers marked "my arithmetic" were computed here from the figures in
unexplained_numbers.md, not taken from a source.

## Candidates

### C1. Polymer-style "most probable" distribution on the size ladder (the pile-up may be the default, not the surprise)
- Field and sources: polymer chemistry. Flory 1936 and 1953 (Principles of
  Polymer Chemistry), Schulz 1939 (Flory-Schulz most-probable distribution);
  Stockmayer 1943, J. Chem. Phys. 11, 45 (branched polymers and the gel point);
  Carothers 1936 (Xn = 1/(1-p)). Unverified.
- Form: if a chain grows or stops step by step with a fixed ratio rho between
  neighbouring sizes, the NUMBER of chains of size n falls geometrically, and
  the MASS in chains of size n is n x that. Polymer chemists therefore always
  report two averages, number-average Mn and weight-average Mw, and the ratio
  Mw/Mn (polydispersity index) because the two look completely different.
  Same thing here on a ladder: sizes 1,2,4,...,512 (levels k = 0..9), count at
  level k proportional to rho^k, cells held at level k proportional to
  (2 rho)^k. So there is a sharp switch at rho = 1/2: below it the cells sit in
  small blocks, above it the cells sit in the top blocks, with the head count
  still dominated by small blocks (median small, busiest huge).
- My arithmetic (one-parameter null, count per level geometric, ladder capped at
  512, mean block size pinned by the storage total R x 512 / N): N = 200, R = 5
  (mean 12.8) gives rho about 0.63, median 2, busiest 10% hold about 77% of the
  cells. Real code N = 50, R = 3 (mean 33 to 37) gives rho about 0.77 to 0.79,
  median 4, busiest 10% hold about 73 to 75%. Compare observed: sim 90% with
  median 1; real 72% and 74% in two runs (matches), 22 to 37% with median 4 to 32
  in the others (does NOT match). So the reading changes: the giant-share runs
  look like the default outcome of "geometric on a doubling ladder with the total
  pinned", and the EVEN runs (and rule B, 18 to 27%, median 32) are the ones
  that need explaining: they are narrower than any geometric ladder.
- Touches: U1 only (also lightly U4, none of the others).
- In the mathematics or only words: in the mathematics. The size-bias effect
  (counts and mass differ by a factor of the size) is exact; whether rho is
  geometric across levels is an assumption (it would hold if up and down moves
  were balanced per level, detailed balance, which our rules do not guarantee).
- Desk test (no new runs, needs final block sizes): per run, histogram of block
  count by level; check whether log(count) against level is a straight line;
  read off rho; compare rho with 0.5 and with the value implied by the storage
  total; predict top-10% share from rho and compare to the observed share. Then
  see whether the even runs are the ones with a flat or one-bump histogram. Also
  report Mw/Mn per run as one number (a polymer chemist's yardstick for "how
  uneven").
- Overlap: batch 1 C1 (gelation: post-gel state is one giant plus many tiny
  things) and C2 (multiplicative tails). This candidate is the cheaper null that
  should be run first; if it fits, C1 and C2 of batch 1 are not needed for the
  giant runs.
- Confidence: plausible (the null is cheap and the size-bias arithmetic is real;
  the geometric assumption is unchecked).

### C2. Abnormal grain growth: the relative-size threshold and the pinning term
- Field and sources: metallurgy and ceramics. Hillert 1965, Acta Metall. 13, 227
  "On the theory of normal and abnormal grain growth"; Zener (via C. S. Smith
  1948) pinning of grain boundaries by second-phase particles; Burke and Turnbull
  1952 (parabolic grain growth law); Humphreys 1997, Acta Mater. 45, 4231
  (unified grain growth theory, a recent follow-up). Unverified, details from
  memory.
- Form: grain radius R changes at a rate proportional to (1/R_crit - 1/R) times
  boundary mobility, where R_crit is the size that neither grows nor shrinks and
  sits near the mean. With the total volume conserved, grains below R_crit
  vanish, the rest coarsen, and the size distribution has a hard upper cutoff at
  roughly 1.5 to 2 times the mean (my memory of the value, unverified).
  Pinning particles subtract a constant from the driving term. Then normal growth
  stalls (everyone is stuck at about the same size), but any grain that gets past
  the cutoff by luck or by a jump keeps growing and swallows the pinned crowd:
  abnormal (secondary) growth, giving one giant among stuck small grains, and a
  bimodal size distribution.
- Match to us: our floor (cannot go below R copies) acts as pinning, and our sizes
  jump by a factor of 2 per move, so a single doubling can carry a block from
  below the cutoff to above it, which smooth growth never does. Whether a giant
  forms then depends on whether one block gets such a jump, and how many chances
  it has (regrowth count: 17 events gave giants, 1 to 13 did not).
- Touches: U1 (two regimes from one rule, run-count dependence). Same family as
  coarsening (batch 1 C5) but adds a specific threshold and a pinning mechanism.
- In the mathematics or words: partly mathematics (the threshold exists in the
  rate equation), partly words (our growth law is not 1/R_crit - 1/R).
- Desk test: from regrowth logs, record block size divided by mean block size at
  every doubling; check whether the runs that end with a giant are the runs where
  some block doubled from at or above about 1.5 times the mean and was never
  overtaken. A single plot per run.
- Confidence: weak to plausible.

### C3. Dead-time tuning rules from process control: how small each leaver's probability must be
- Field and sources: chemical process control. Ziegler and Nichols 1942, Trans.
  ASME 64, 759 (ultimate gain and period); Rivera, Morari and Skogestad 1986,
  Ind. Eng. Chem. Process Des. Dev. 25, 252 (internal model control tuning);
  Skogestad 2003, J. Process Control 13, 291 (SIMC rules: for an integrator with
  dead time theta, gain Kc = 1/(k (tau_c + theta)), safe choice tau_c = theta,
  so Kc = 1/(2 k theta)); Bristol 1966, IEEE Trans. Autom. Control 11, 133
  (relative gain array for interacting loops); Watanabe and Ito 1981, IEEE Trans.
  Autom. Control 26, 1169 and Normey-Rico and Camacho 2007 (book, Control of
  Dead-time Processes), predictors for integrating plants. Unverified.
- Form: coverage is an integrator (each join or leave adds or removes one) seen
  through a delay L. A controller of loop gain k times delay L stays calm below
  about 0.5 (SIMC safe value), starts to overshoot above roughly 0.5 to 1, and
  oscillates for ever at pi/2 (the Wright and Hutchinson bound is the same pi/2,
  so that part is already known to us). New part: with N controllers reading the
  same aggregate, the loop gain is the SUM of their gains, so each one must use
  1/N of the budget (Bristol's point: interacting loops are not independent).
  In our terms: with c holders and target R, the expected number of leavers per
  update should be about (c - R) x (update period / (2 L)), not the full
  surplus, once L is longer than one update period. This gives a number for the
  damping factor in the damped-leaving rule (SUMMARY.md), where the earlier
  scan only said "damped further by staleness".
- Variant (not in the scan: Smith predictor for others' actions): the sim "knows
  its own actions", but not other players' actions still in flight. A filtered
  Smith predictor for integrators would subtract the expected in-flight leaves,
  rate of observed leaves per cell times L, from the displayed copy count c
  before testing for surplus. Cheap to try.
- Touches: F5 directly, F1 and F2 partly.
- In the mathematics or words: mathematics (it is a loop-gain and delay
  bound), but our decision is a threshold (leave or not) not a linear gain, so
  numbers carry over only roughly. The 0.5 and pi/2 are for smooth linear loops.
- Desk test: sweep a damping factor phi in leave probability
  phi x (c - R) / c, with L set; plot overshoot and oscillation against phi x
  L / period. Prediction: calm below about 0.5, overshoot around 1, sustained
  oscillation near 1.6. Then check the N-sharing rule: keep phi x L fixed while N
  changes; if the divide-by-N picture is right, the best phi should not change
  with N (because (c - R) / c already divides the surplus among the c holders).
  Then add the in-flight subtraction and compare.
- Confidence: plausible (knobs and tests are concrete; the safe numbers are for
  linear loops).

### C4. Proof-test interval formulas and common-cause failure factors (engineering reliability of redundant structures)
- Field and sources: functional safety and structural reliability. IEC 61508-6
  Annex B (average probability of failure on demand for 1ooN and MooN systems
  with a proof-test interval T, including beta-factor common cause); Fleming 1974
  (beta-factor); Mosleh et al. 1988, NUREG/CR-4780 (alpha factor and multiple
  Greek letter models); Esary and Proschan 1963, Technometrics 5, 191 (minimal cut
  bounds); aircraft damage tolerance rules (FAR 25.571, 1978: structure must stay
  safe after one element fails until the next inspection, inspection interval a
  fraction of the time a detectable flaw takes to become critical). Unverified.
- Form: with R independent copies each failing at rate lambda and a failure
  noticed only at the next check, T apart (our staleness L plays that role), the
  chance that ALL R are gone before the next check is about
  (lambda T)^R / (R + 1) (average of (1 - e^{-lambda t})^R over [0, T]). With a
  common-cause fraction beta that takes a whole group at once, add about
  beta x lambda x T / 2, which almost always dominates once R is 3 or more. This is
  the same thing as "only minimal holder sets matter" (F3, Janson), written the
  way safety engineers write it, and it shows when the group term beats the
  independent term (break-even at (lambda T)^(R-1) of order beta).
- Touches: F3 (provider-correlated loss, which the Janson search found nothing
  for: superseded_check.md), F1 (loss during the stale window), U6 (all losses at
  the storm instant: the storm is a common-cause event with beta large, and the
  independent term is negligible by comparison, so no loss "during repair" is the
  expected result, not a surprise).
- In the mathematics or words: mathematics, and cheap, but not a new law (it is
  Bonferroni first term plus a group term).
- Desk test: for the provider-correlated layouts, compute loss probability as
  independent term + sum over provider groups of group-failure probability times
  P(all holders of some cell are inside the failed groups), and compare with the
  simulated loss and Janson's mu. Predicted: the group term explains most of the
  difference between layouts with the same storage (U2) if the layouts differ in
  how holders spread across providers.
- Confidence: plausible (framing and a tidy formula; no number unexplained
  becomes explained).

### C5. Nucleation-and-growth covering kinetics (Kolmogorov, Johnson-Mehl, Avrami) for the time to close the last gap
- Field and sources: crystallisation kinetics. Kolmogorov 1937, Izv. Akad. Nauk
  SSSR Ser. Mat. 3, 355; Johnson and Mehl 1939, Trans. AIME 135, 416; Avrami
  1939 to 1941, J. Chem. Phys. 7, 1103; 8, 212; 9, 177; Lander and Waterman 1988,
  Genomics 2, 231 (the same coverage law written for DNA fragments; same as Shepp,
  already known). Unverified.
- Form: random nucleation at rate I per unit length and time, fronts moving at
  speed v. The uncovered fraction of a line at time t is exp(-I v t^2) (the 1D
  Avrami exponent is 2). On a ring of S cells, the expected number of uncovered
  stretches reaches one at t* = sqrt(ln S / (I v)), and the last gap to close has
  a Gumbel-like timing spread across runs.
- Touches: U5 (settle time and its run-to-run spread, only one network size so
  far), F1 and U4 weakly (the regrowth wave about 90 s in).
- In the mathematics or words: the form of the covering is exact; our growth is a
  doubling of an aligned block, not a front at constant speed, so the t^2 and the
  sqrt(ln S) probably do not carry over unchanged.
- Desk test: after a storm, record the time each cell is covered back to R. Plot
  ln(-ln(fraction uncovered)) against ln t; slope near 2 means Avrami 1D, slope
  near 1 means plain exponential gossip. Then check whether time-to-last-gap
  grows like sqrt(ln S) against the ring size.
- Confidence: weak.

### C6. Zero-order ultrasensitivity (Goldbeter-Koshland switch) for "same rule, two regimes"
- Field and sources: biochemical kinetics (enzyme chemistry). Goldbeter and
  Koshland 1981, PNAS 78, 6840. Unverified.
- Form: two opposing enzymes (add and remove a label) both working at their
  saturated rate give the steady fraction of labelled substrate as a closed-form
  function (the Goldbeter-Koshland function) that flips from nearly 0 to nearly
  1 over a tiny change in the ratio of the two rates; the effective Hill
  coefficient can be 10 or more. Away from saturation the response is smooth.
- Match to us: grow and shrink are two opposing processes acting at their own
  rates regardless of how many players want to act (the saturated case), so one
  rule near the balance point gives either regime depending on tiny differences
  such as the number of regrowth events (U1).
- In the mathematics or words: mostly words. Our blocks have 10 levels, not a
  two-state substrate; C1 already predicts a threshold on the ladder (rho = 1/2)
  with no saturation assumption needed.
- Desk test: only if C1 fails. Measure the net up-rate and down-rate per level
  across runs and check whether the ratio is within a few percent of 1 in the
  giant runs.
- Confidence: weak.

## Near misses (one line each)

- Fibre bundle with local load sharing and chain-of-bundles strength (Harlow and
  Phoenix 1978, J. Appl. Probab.; Smith 1980): failure dominated by the smallest
  critical cluster, count of such clusters times its probability. That is the
  same quantity as U2's "number of minimal holder sets" and Janson's mu; no new
  formula.
- Minimal cut sets and importance measures (Esary-Proschan; Birnbaum 1969;
  Fussell-Vesely 1974): useful for ranking which holder or provider matters most;
  folded into C4.
- Brusselator, Oregonator (BZ): Hopf bifurcation when a feeding parameter passes
  1 + A^2 (Prigogine and Lefever 1968; Field, Koros and Noyes 1972); same
  oscillation-from-delayed-feedback family as Wright and Hutchinson, no formula
  for our counts.
- Chemical reaction network theory: deficiency zero theorem (Feinberg 1972; Horn
  and Jackson 1972) says weakly reversible deficiency-zero networks have one
  equilibrium and no oscillation for any rate constants; Anderson, Craciun and
  Kurtz 2010 (Bull. Math. Biol. 72, 1947) gives product-form Poisson stationary
  distributions for complex-balanced networks. That is the on/off Poisson holder
  count we already have (M/G/infinity), and our reactions with a delayed
  threshold do not satisfy mass action, so the theorems do not apply.
- Persistence and siphons (Angeli, De Leenheer and Sontag 2007, Math. Biosci.
  210, 598): "zero holders for a cell" is an absorbing siphon, which is the right
  language for permanent loss; no numbers, and the theorem only says loss is
  possible when there is no conserved quantity covering the siphon.
- Frank 1953 autocatalysis with mutual antagonism, and Szathmary and Gladkih 1989
  (J. Theor. Biol. 138, 55) parabolic growth gives coexistence, exponential gives
  survival of the fittest: same winner-takes-all criterion as batch 1 C1.
- Langmuir adsorption, competitive adsorption, Vroman effect (transient overshoot
  then displacement), reversible random sequential adsorption (Krapivsky and
  Ben-Naim 1994; Talbot, Tarjus and Viot 2000): slow logarithmic compaction, ours
  settles in tens of seconds; Vroman gives an overshoot shape but no size law for
  U4.
- Catalyst poisoning, ZGB model (Ziff, Gulari and Barshad 1986, PRL 56, 2553), and
  absorbing-state transitions (directed percolation class, Hinrichsen 2000,
  Adv. Phys. 49, 815; contact process lambda_c about 3.30 in 1D, Harris 1974):
  the right class for "zero holders is absorbing, local regrowth", but our cells
  are not spatial lattice sites with nearest-neighbour spreading, and all
  critical numbers are for infinite systems.
- Carothers equation Xn = 1/(1 - p) (hyperbolic divergence near full conversion):
  a candidate form for U3 as cost = c0 / (1 - g x kappa) with g the ignored
  fraction; my arithmetic with g = ignored/200 gave a kappa that is not constant
  (3.7 then 1.8), so no.
- U3 arithmetic, no law found: at 70% online, re-fetch growth above the delay-0
  value rises as ignored^1.7 (and delay^1.6), at 90% online as delay^1.1 (my
  arithmetic from the table). Superlinearity appears only when the ignored share
  is large, consistent with pairwise or higher-order interactions plus saturation
  (mass-action collisions); not a named law.
- Battery ageing: SEI growth gives capacity fade proportional to sqrt(t)
  (Pinson and Bazant 2013, J. Electrochem. Soc. 160, A243); "knee" in ageing curves
  from a feedback between lost capacity and local current density (Attia et al.
  2022, J. Electrochem. Soc. 169, 060517): slow then sudden turn-up, same shape
  as U3 growth, but no formula that maps.
- Corrosion pitting: deepest pit follows a Gumbel (extreme value) law (Kowaka
  1994 book; Gumbel 1958); pit stability product (Galvele 1976): threshold for
  runaway versus self-repair. The Gumbel form gives "largest of N" scaling for
  the busiest block (roughly ln N / ln(1/rho) levels), already implied by C1.
- Virus capsid assembly and kinetic trapping (Zlotnick 1994; Hagan and Chandler
  2006, Biophys. J. 91, 42): with a conserved pool, fast nucleation starves
  partial assemblies. Shape fits "all regrow at once, nobody completes", but we
  have no conserved pool that actually runs out.
- Self-healing materials (White et al. 2001, Nature 409, 794): healing agent runs
  out after a few events; nothing to compute.
- Boiler "shrink and swell" and inverse response from right-half-plane zeros
  (Astrom and Bell 2000, Automatica 36, 363): U4's dip, rebound, settle looks like
  two paths of opposite sign with different speeds; same fit as batch 1 C6
  (Kovacs), a description and not a law.
- Distillation column control with large dead time and interaction (Skogestad,
  Luyben): the interaction part is Bristol's RGA, folded into C3.
- DNA storage redundancy: Poisson coverage of oligo pools needing about 5 to 10x
  (Grass et al. 2015, Angew. Chem.; Erlich and Zielinski 2017, Science 355, 950,
  fountain codes at about 1.07 overhead) and overdispersed copy numbers (Heckel
  et al. 2019, Nat. Commun. 10, 223): same coverage and erasure-code results
  already known to us.
- Stockmayer gel point (critical conversion 1/(f - 1)): a branching-process
  threshold, already near-missed as Galton-Watson in batch 1.

## Coverage list

- Chemical kinetics and reaction networks (mass action, deficiency, persistence):
  near misses only.
- Oscillating reactions (BZ, Brusselator, autocatalysis): near misses; Frank
  autocatalysis same as batch 1 C1.
- Catalysis, adsorption, competitive adsorption, poisoning: near misses (Vroman,
  RSA, ZGB).
- Polymerisation (Flory-Schulz, Carothers, Stockmayer): C1; Carothers as near miss.
- Crystallisation and recrystallisation (JMAK): C5.
- Grain growth and Ostwald ripening: C2 (and batch 1 C5).
- Electrochemistry and battery degradation: near miss (sqrt(t), knee).
- Corrosion: near miss (Gumbel, pit stability).
- Materials reliability and redundancy (fibre bundles, damage tolerance,
  fail-safe, common-cause): C4, fibre bundle near miss.
- Self-assembly and self-healing: near misses (capsid trapping, vascular healing).
- Process control (Ziegler-Nichols, IMC/SIMC, Smith predictor for integrators,
  RGA): C3.
- Distillation control: folded into C3.
- Combinatorial chemistry and coding (DNA storage): near miss only.
- Added: enzyme kinetics and signalling (Goldbeter-Koshland): C6.
- Added: functional safety standards (IEC 61508 style formulas): C4.
- Added: absorbing-state phase transitions in surface chemistry (ZGB): near miss.
- Not looked at: sol-gel and colloid chemistry beyond polymers, electroplating,
  chromatography.

## Best next step

Run C1 first, because it needs no new simulation: histogram block counts by
level from the existing final-state dumps, fit rho, and compare top-10% share and
median against the prediction. If it fits, the question to chase becomes why the
even runs and rule B are narrower than geometric (a sign of coordination), not why
the giant runs are uneven. Then C3 as a one-parameter sweep on the existing
simulator.
