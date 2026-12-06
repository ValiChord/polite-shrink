# Wide search, batch 4: ecology, evolution, epidemiology, social insects, animal behaviour

Citations are from memory unless marked. Five were checked by web search (marked
VERIFIED: the paper exists with the authors, venue and year given; the search
returned abstracts and summaries only, so "says what I claim" is checked at
abstract level). Numbers marked "my arithmetic" were worked out here.

Headline: ecology's best offering is a family of ready-made null models for U1
(species-abundance distributions, with the Ewens / Hubbell one-parameter family
as the stationary version of batch 3's drift idea), a history-dependence test
from social-insect threshold models, and a clean formula for the "everyone sees
R+1 and leaves" failure (volunteer's dilemma). Quasi-cycles give a mechanism for
U4 and the spread in U5. Nothing here explains U2, U3 or U6.

## Candidates

### C1. Species-abundance distributions as a menu of nulls for U1: geometric series, broken stick, log-series, Poisson-Dirichlet (Hubbell/Ewens)
- Field and sources: community ecology. Motomura 1932 (geometric series, "niche
  pre-emption": each species takes a fixed fraction k of what is left); MacArthur
  1957, Proc. Natl. Acad. Sci. 43, 293 (broken stick: random cut of a unit);
  Fisher, Corbet and Williams 1943, J. Anim. Ecol. 12, 42 (log-series); Preston
  1948, Ecology 29, 254 (lognormal); Ewens 1972, Theor. Popul. Biol. 3, 87
  (sampling formula); Hubbell 2001, The Unified Neutral Theory of Biodiversity
  and Biogeography, Princeton (zero-sum community, fixed total J individuals,
  new species enter at rate nu, theta = 2 J nu); Etienne 2005, Ecol. Lett. 8,
  253 (sampling formula, VERIFIED exists; Ewens link confirmed via later
  citations). Kingman 1975 (Poisson-Dirichlet) from memory, unverified.
- Form: with a FIXED total split among many holders, new holders entering at a
  small rate and size-neutral birth and death, the stationary shares follow
  Poisson-Dirichlet(theta). One parameter theta decides everything: theta small,
  one giant holds nearly all; theta around 1, largest share about 0.6 (my
  recollection of the PD(1) mean, unverified); theta large, many equal shares.
  The families differ in the top-10% share, so the share plus the rank-abundance
  curve tells them apart: broken stick gives about 33% (my arithmetic, same as
  batch 3), geometric series gives a straight line on log-size against rank and
  a large top share (same as batch 2 C1), log-series gives a convex line.
- Touches: U1. This is the stationary version of batch 3 C1. Batch 3's pure
  Moran drift has no stationary state (it ends in one giant); adding "a block
  born at the floor of 1 cell" as the immigration term gives a stable
  theta-family, which could explain why the same rule gives either regime
  without needing an event-count clock.
- Mathematics or words: mathematics, if regrowth is size-neutral. Our total is
  near conserved, birth at the floor exists (player rejoining at 1 cell), and
  sizes are powers of two (breaks the continuous form; use shares, not counts).
- Desk test (no new runs, final block sizes only): for each run, rank sizes,
  fit theta from the number of distinct size levels or from the top share, then
  predict top-10% share and compare. Check whether theta falls with regrowth
  count. If rule B's 18-27% needs theta far above the others, B is coordinated
  (not neutral).
- Overlap: batch 1 C2/C3, batch 2 C1, batch 3 C1. This candidate adds the
  stationary one-parameter family and the competing named shapes in one place.
- Confidence: plausible.

### C2. Response-threshold reinforcement: specialists appear only above a critical group size; history, not size, decides who does the work
- Field and sources: social-insect division of labour. Bonabeau, Theraulaz and
  Deneubourg 1996, Proc. R. Soc. B 263, 1565 (fixed thresholds: engage with
  probability s^n/(s^n + theta^n), stimulus s rises with unmet work and falls with
  the number of workers); Theraulaz, Bonabeau and Deneubourg 1998, Proc. R. Soc.
  B 265, 327 (reinforcement: threshold falls when you do the task, rises when you
  do not); Gautrais, Theraulaz, Deneubourg and Anderson 2002, J. Theor. Biol.
  215, 363 (VERIFIED: with demand scaled to colony size, differentiation among
  individuals rises; with two tasks specialists appear only above a threshold
  colony size; small colonies stay undifferentiated). Beshers and Fewell 2001,
  Annu. Rev. Entomol. 46, 413 (review, unverified).
- Form: theta_i(t+1) = theta_i - xi (if i did the task) or + phi (if not),
  clipped to [theta_min, theta_max]. Positive feedback on the individual's own
  history. Result: bimodal activity, a few do most of the work; the transition
  is in group size N and in the ratio xi/phi.
- Touches: U1 (two regimes, giants after many events; N and event count as the
  controls), F5. Differs from batch 1 C1 (size-biased) and batch 3 C1 (neutral):
  here a player's chance to regrow depends on how many times IT regrew before,
  not on its size.
- Second use, F1/F2/F5: with FIXED heterogeneous thresholds (no learning) the
  number active is the number of thresholds below the stimulus, a nested, ordered
  response; only players at the boundary can disagree under a stale view. That is
  a deterministic "rank among visible holders, leave only if rank > R" rule, which
  is rendezvous (highest-random-weight) hashing in other words, so it is known in
  our field and only the error analysis is new (a double leave needs two
  players whose stale views disagree about rank at the boundary).
- Mathematics or words: mathematics for the threshold update; our rules are not
  of this form, so only the test below carries over.
- Desk test: from the regrowth log, for each event ask whether the player that
  regrew had regrown before (history) beyond what its size predicts: logistic
  fit of "regrew" on log size and on past regrowth count. A clear positive
  history term in rule A and none in rule B is the Theraulaz signature. Rank-rule
  test: replace the random leave by "leave iff your hash rank among visible
  holders > R" and compare simultaneous-leaver variance with the damped rule.
- Confidence: plausible (test is cheap and separates three explanations).

### C3. Volunteer's dilemma with a threshold: the exact failure probability when everyone mixes on the same stale count
- Field and sources: evolutionary game theory in biology and sociology. Diekmann
  1985, J. Conflict Resolution 29, 605 (VERIFIED: exists; mixed-strategy
  equilibrium, and the paradox that larger groups are less likely to get a
  volunteer); Weesie and Franzen 1998, J. Conflict Resolution 42, 600 (cost
  sharing, unverified); Archetti 2009, J. Theor. Biol. 261, 475 (k volunteers
  needed, unverified); Archetti and Scheuring 2011, J. Theor. Biol. (review,
  unverified).
- Form: c players, at least R must stay. Each stays independently with
  probability p. A player is pivotal with probability
  C(c-1, R-1) p^(R-1) (1-p)^(c-R); the symmetric equilibrium sets
  pivotal probability times benefit equal to the cost of staying. The chance
  that fewer than R stay is then the Binomial(c, p) lower tail, which is
  never zero. It is the exact version of "R+1 seen, both leave": with c = R+1
  and leave probability q, loss needs two leavers, probability about
  C(c,2) q^2 (my arithmetic, matches the first-order term of batch 3's coin
  toss baseline).
- Touches: F1, F2 (and F5 through the shared stale count).
- Mathematics or words: mathematics, but the economics (a cost to stay, a benefit
  for coverage) is not ours; only the algebra of independent mixing against a
  pivotal threshold carries over. No staleness in the original.
- Desk test: given the observed leave probability per round and c, compute the
  predicted rate of dropping below R and compare with the sim. The paradox
  says the tail does not fall as c grows if p is held fixed; check whether our
  loss rate rises or falls with c at the same (c-R)/c rule.
- Overlap: Mitzenmacher and the minority game (batch 1 C4); a game-theory batch
  may list it. Confidence: weak to plausible (formula is exact, but it is
  the binomial tail we may already compute).

### C4. Quasi-cycles and critical slowing down: why a stable loop still rings, and why settling times spread
- Field and sources: theoretical ecology and epidemiology. Nisbet and Gurney
  1982, Modelling Fluctuating Populations (Wiley, unverified); McKane and Newman
  2005, Phys. Rev. Lett. 94, 218102 (VERIFIED: exists; "resonant amplification
  of demographic stochasticity", cycles in finite populations although the
  deterministic model is damped); Alonso, McKane and Pascual 2007, J. R. Soc.
  Interface 4, 575 (stochastic amplification in epidemics, unverified); Scheffer
  et al. 2009, Nature 461, 53 (early warning: variance and lag-1
  autocorrelation rise as the return rate goes to zero, unverified).
- Form: a delayed negative-feedback loop below its Hopf threshold (loop gain x
  delay < pi/2, Wright/Hutchinson, already known) has a damped focus with
  frequency omega0 (period about 4 x delay) and damping Gamma. With random
  events of strength sigma^2 / N the stationary power spectrum is
  S(omega) = (noise) / ((omega0^2 - omega^2)^2 + Gamma^2 omega^2): a noisy
  peak at omega0, sustained forever, with relative amplitude about N^(-1/2).
  Return time is 1/Gamma and diverges as the threshold is approached.
- Touches: U4 (rebounds and 0-9 regrowth events per 30 s with nothing failing at
  N = 12: expected from noise and a nearly undamped loop, larger when N is small),
  U5 (run-to-run spread of settling time grows near the threshold), F5.
- Mathematics or words: mathematics (van Kampen system-size expansion). Our
  decision is a threshold, not a smooth gain, so omega0 and Gamma must be
  measured, not computed.
- Desk test: take the total-held time series at steady state. (1) Power spectrum:
  is there a peak near 1/(4 L)? (2) Amplitude against N: relative fluctuation
  should fall as N^(-1/2); at N = 12 the rebounds then follow. (3) Lag-1
  autocorrelation and variance against delay: a rise toward the edge
  predicts the settle-time spread of 78-195 s. Cheap: needs only existing series
  and one sweep of N.
- Confidence: plausible (mechanism fits the observations at N = 12 and 50; the
  parameters are unmeasured).

### C5. Quorum with cross-inhibition: how a symmetric group with no leader breaks a tie without deadlock (F2)
- Field and sources: collective decisions in honeybees and rock ants. Seeley et
  al. 2012, Science 335, 108 (VERIFIED: exists; stop signals from scouts for one
  site aimed at scouts for the rival site give cross inhibition, which in the
  models breaks deadlock between equal sites); Seeley and Visscher 2004, Behav.
  Ecol. Sociobiol. 56, 594 (quorum during nest-site choice, unverified); Franks
  et al. 2003, Proc. R. Soc. B 270, 2457 (speed versus accuracy, quorum
  threshold, unverified); Marshall et al. 2009, J. R. Soc. Interface 6, 1065
  (optimal decision-making, equivalence with sequential tests, unverified);
  Pais et al. 2013, PLoS ONE 8, e73216 (value-sensitive decisions with cross
  inhibition, unverified).
- Form: groups A and B with rates of recruitment and of inhibition; with
  cross inhibition the symmetric state is a saddle (pitchfork), so any noise
  tips the group to one side and it then stays there. Without inhibition equal
  options leave a neutral line (a deadlock). Acting needs a quorum: individuals
  commit only when the number of already committed neighbours passes a
  threshold, which trades speed for accuracy.
- Touches: F2 (m identical, at most j leave, nobody in charge, no endless
  back-off). The cross-inhibition term is the mathematical form of "if I hear
  someone else is also leaving, I stop", the common withdraw rule; quorum is
  the token. Deadlock breaking by a saddle is the same as random back-off.
- Mathematics or words: partly mathematics (the bifurcation is a known two-
  variable system); the "at most j" cap is not in the bee models, which want
  one winner, not j.
- Desk test: for m identical leavers with a cap j, simulate the cross-inhibition
  form (leave rate falls with the number seen leaving) against random back-off;
  count deadlocks and over-cap events.
- Confidence: weak (shape, framing; the behaviours are already covered by
  random back-off and mutual exclusion).

## Near misses (one line each)

- Ideal free distribution (Fretwell and Lucas 1970, Acta Biotheor. 19, 16; Parker
  1978): equilibrium is occupancy proportional to resource, not a floor of R; with
  imperfect or stale information the standard finding is undermatching (Kennedy
  and Gray 1993, Oikos 68, 158); fits F5 in words, no formula for our counts.
- Ideal despotic distribution (Fretwell 1972): first arrivals take the best
  patches, later ones get less; words-only match to the pile-up in U1, subsumed by
  C1 and C2.
- Territory-size distributions and Voronoi packing (Tanemura and Hasegawa 1980,
  J. Theor. Biol. 82, 477; Adams 2001, Annu. Rev. Ecol. Syst. 32, 277): in one
  dimension random spacing is exponential and repulsion gives Wigner-like spacing;
  our blocks overlap R times so they are not a partition. Possible only for the
  gaps between block edges.
- Territory economics (Brown 1964, Wilson Bull. 76, 160; Schoener 1983, Am. Nat.
  122, 240) and floaters as a buffer (Brown 1969, Wilson Bull. 81, 293): a
  floater that fills a vacated territory is a hot spare, same as batch 3's dormant
  origins; no numbers.
- Levins metapopulation with habitat destruction and the rescue effect (Levins
  1969; Nee and May 1992, J. Anim. Ecol. 61, 37; Tilman et al. 1994, Nature 371,
  65; Hanski incidence function): occupancy p* = 1 - h - e/c, with "ignored
  players" as destroyed habitat, gives a threshold and a slow extinction debt,
  but a linear drop, not the faster-than-linear U3 growth, and no formula for
  the copy cost.
- Moran effect and synchrony raising metapopulation extinction (Heino et al. 1997,
  Proc. R. Soc. B 264, 481): effective number of independent patches falls with
  correlation, same as the design effect and the beta factor in batch 2 C4.
- Island biogeography (MacArthur and Wilson 1967): equilibrium where immigration
  equals extinction and pure turnover at equilibrium; fits "regrowth with nothing
  failing" in words (U4) but gives only a Poisson-like count.
- Marginal value theorem (Charnov 1976, Theor. Popul. Biol. 9, 129; Oaten 1977;
  Green 1980): leave a patch when the instantaneous gain equals the long-run
  average; residence time rises with travel time. Words for F1, and the
  rejoining cost is a travel time (U3), but there is no stale-cue version with a
  formula.
- Foraging-rate regulation in harvester ants (Prabhakar, Dektar and Gordon 2012,
  PLoS Comput. Biol. 8, e1002670, unverified; Greene and Gordon 2007): additive
  increase and multiplicative decrease from return rates, the same as TCP, already
  known to us.
- Bet hedging and seed banks (Cohen 1966, J. Theor. Biol. 12, 119; Venable and
  Brown 1988; Childs et al. 2010, Proc. R. Soc. B 277, 3055; Chesson and Warner
  1981): optimal dormant fraction tracks the probability of a bad year, a two-state
  chain like F4; same as batch 3's persisters; no law for U3.
- Insurance eggs and brood reduction (Dorward 1962; Forbes and Mock): a spare used
  only if the first fails, same as dormant origins.
- Delayed SIRS and temporary immunity (Hethcote, Stech and van den Driessche
  1981, SIAM J. Appl. Math. 40, 1; Taylor and Carr 2009, J. Math. Biol. 59, 841):
  oscillations from a fixed recovered period, which is our "ignored but online"
  stage, but our offline flicker is exogenous, not contagious, so the infection
  feedback that causes the cycle is missing. The ignored count itself is a
  renewal-reward quantity (rate of returns times mean ignored time), i.e. Little.
- Herd immunity threshold 1 - 1/R0, pulse vaccination (Agur et al. 1993, PNAS 90,
  11698), household clustering (Ball, Mollison and Scalia-Tomba 1997, Ann. Appl.
  Probab. 7, 46): threshold on coverage and clustering of the unprotected, same
  message as F3 (the group that is lost together matters), no new formula.
- Quarantine release timing, incubation-based (Lauer et al. 2020): words only.
- Cooperative breeding and helper queues (Kokko and Johnstone 1999, Proc. R. Soc.
  B 266, 571; Kokko and Sutherland 1998, Am. Nat. 152, 354): a ranked queue to
  inherit a vacancy is the same ordered rule as C2's rank; no numbers.
- Fish shoal quorum (Ward et al. 2008, PNAS 105, 6948; Sumpter et al. 2008,
  Theory Biosci. 127, 177) and bird roost departures (Ward and Zahavi 1973):
  Hill-type quorum response with exponent above 1; same as the threshold function
  in C2 and C5, no new mathematics.
- Migration departure and arrival competition (Kokko 1999, J. Anim. Ecol. 68,
  940): a mixed stopping-time distribution when many compete for early arrival,
  the war of attrition (Maynard Smith 1974, J. Theor. Biol. 47, 209) gives an
  exponential random persistence time; same as randomised back-off, known.
- Forest-fire models and disturbance (Drossel and Schwabl 1992, PRL 69, 1629;
  Malamud et al. 1998, Science 281, 1840; Connell 1978, Science 199, 1302):
  slow regrowth, fast burn, power-law fire sizes; a sawtooth, not our overshoot
  and rebound, and batch 1 already covered SOC.
- Nicholson's blowflies and Hutchinson delay: skipped as already known.
- Predator-prey with delays in general (Gurney, Blythe and Nisbet 1980, Nature
  287, 17): period about 4 x delay, same pi/2 bound already known.
- Taylor's power law (Taylor 1961, Nature 189, 732; Cohen and Xu 2015, PNAS 112,
  7749): variance = a mean^b with b between 1 (Poisson) and 2 (full synchrony);
  a one-number measuring stick for herding, duplicates batch 1 C4.
- Species-area law and Preston's canonical z = 0.262 (Preston 1962, Ecology 43,
  185): no matching number in U1 to U6.

## Coverage list

- Territoriality, territory-size distributions, packing: near misses (Voronoi,
  economic defendability); nothing firm.
- Ideal free and ideal despotic distributions (Fretwell-Lucas): near misses.
- Metapopulations (Levins, incidence function, rescue effect, extinction debt):
  near misses; Moran effect near miss.
- Island biogeography: near miss.
- Species-abundance distributions and neutral theory (broken stick, log-series,
  Hubbell, Ewens): C1.
- Foraging and marginal value theorem: near miss.
- Delayed population cycles other than blowflies (Hutchinson, lynx-hare, quasi-
  cycles): C4 and a near miss.
- Bet hedging, seed banks, dormancy: near miss.
- Epidemiology (SIS/SIR threshold, herd immunity, waning, pulse vaccination,
  quarantine timing): near misses; nothing explains U3.
- Social insects (response thresholds, reinforcement, task switching, harvester-ant
  regulation): C2 and a near miss.
- Nest-site selection quorum, honeybee swarm decisions: C5.
- Collective animal behaviour (shoals, roosts, migration departure): near misses.
- Cooperative breeding and helpers: near miss.
- Seed and egg redundancy (insurance eggs): near miss.
- Forest fire and disturbance ecology: near miss.
- Added: evolutionary game theory (volunteer's dilemma, war of attrition): C3 and
  a near miss.
- Added: stochastic population dynamics (quasi-cycles, critical slowing down): C4.
- Added: Taylor's law and aggregation indices (Lloyd, Iwao): near miss.
- Not looked at: food-web stability (May 1973 and the stability-complexity
  debate), sex ratio and local mate competition, host-parasite coevolution,
  phenology models.

## Best next step

Two cheap passes on data we already have. (1) Final block sizes per run: fit the
one-parameter Poisson-Dirichlet theta and compare the top share with the observed
share (C1), and check whether the regrow event depends on that player's own past
regrowth count (C2); this separates neutral, size-biased and history-driven
explanations of U1. (2) The steady-state total-held series: spectrum, N scaling of
the relative fluctuation, lag-1 autocorrelation against delay (C4).
