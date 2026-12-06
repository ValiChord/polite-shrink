# Wide search, batch 8: medicine, agriculture, earth science, military/OR, linguistics, archives, sport, music, psychology, sociology of knowledge, law, history

Citations are from memory unless marked. Three were checked by web search
(Cisne 2005, Cepeda 2008, Kestemont 2022): marked VERIFIED (existence and
headline claim only; I read abstracts and press coverage, not full papers).
Everything else is UNVERIFIED. Nothing here explains U1/U2/U5. The useful
yield is for U4/U6 (aftershock clustering), F4 (refresh timing, survival
of copies) and F1/F5 (harvest and reservoir rules).

## Candidates

### C1. Omori-Utsu law and ETAS / Hawkes branching: clustered rebounds after a shock (U4, U6, U1)
- Field and source: seismology. Omori 1894; Utsu 1961 (modified Omori: rate
  n(t) = K / (t + c)^p, p near 1); Ogata 1988, JASA 83, 9 (ETAS: every event,
  including aftershocks, triggers its own aftershocks); the same thing is the
  Hawkes self-exciting process (Hawkes 1971, Biometrika). UNVERIFIED.
- Form: event rate = background mu + sum over past events of g(t - ti), with
  g a power-law kernel. Branching ratio n = mean number of direct "children"
  per event. n < 1: clusters die out, total cluster size has mean 1/(1-n),
  heavy-tailed near n = 1. n >= 1: runaway. Gutenberg-Richter (more small
  events than big, log-linear) is the size law that goes with it.
- Touches: U4 (count and timing of regrowth rebounds after the big shrink),
  U6 (why losses bunch on one tick), and U1 (the giant appears "after a wave
  of regrowth": a cluster of triggered events).
- In the mathematics or in words? In the mathematics, if regrowth events
  really trigger further regrowth (a block that regrows lowers coverage view
  for neighbours, who regrow). That is a testable claim, not an assumption.
- Test (desk): from the logged regrowth timestamps in the N = 12 and N = 50
  runs, fit a Hawkes process with exponential and with power-law kernels.
  Read off the branching ratio n. If n is clearly above 0 even with nothing
  failing, regrowth is self-exciting, and the 0-9 events per 30 s is a
  cluster-size distribution (mean 1/(1-n)). Then check whether the 72-74%
  pile-up runs are the high-n tail. Also: time between shrink wave and
  rebounds against 1/(t+c)^p.
- Confidence: plausible. Cheap, uses data we already log.

### C2. Optimal spacing of refresh: the gap-to-retention ratio (F4, F1)
- Field and source: cognitive psychology. Ebbinghaus 1885 (forgetting curve);
  Cepeda, Vul, Rohrer, Wixted and Pashler 2008, Psychological Science 19,
  1095 (VERIFIED: optimal gap between study sessions rises with the time the
  memory must last, and as a share of that time falls from about 20-40% at a
  1-week horizon to about 5-10% at a 1-year horizon); Pavlik and Anderson 2005
  and 2008 (ACT-R model: each review raises the next decay slowdown; optimal
  schedules computed from it); Wixted and Ebbesen 1991 (forgetting is a power
  law, not an exponential); Settles and Meeder 2016 (half-life regression,
  p = 2^(-gap/h), used by Duolingo). Latter three UNVERIFIED.
- Form: retention after gap t is about (1 + t/tau)^(-p) with p < 1 (decreasing
  hazard); refreshing at the right moment multiplies the half-life by a
  factor, so intervals grow geometrically. The optimal refresh is a fixed
  fraction of the horizon, and that fraction shrinks as the horizon lengthens.
- Touches: F4 and U3. A returning player is "re-learned" only after delay D
  and a re-fetch costs copying. The refresh question is the same: when is
  re-fetching worth it versus trusting a copy that may have decayed. Also
  links to batch 7 C3 (decreasing hazard): both say the longer a player has
  been away, the less likely it is back soon.
- In the mathematics or in words? The power-law retention is the same
  mathematics as a decreasing-hazard (Pareto/Weibull with shape < 1) off-spell.
  The "optimal gap is a fraction of horizon" rule is a transferable shape, not
  a number.
- Test (desk): replace the fixed D with D = a fraction of time-since-last-seen
  (a growing, geometric re-check schedule: check at 1, 2, 4, 8 ... T) and see
  whether re-fetch cost in the U3 table falls versus the flat delay. Sweep
  the fraction (0.05 to 0.4) and see if a ridge appears.
- Confidence: plausible for the rule; weak for the specific percentages.

### C3. Copying versus loss for ancient texts: branching-process survival and unseen-species counts (F3, F4)
- Field and source: manuscript studies and ecology. Cisne 2005, Science 307,
  1305 ("How Science Survived": treats surviving copies as a population with
  logistic growth in copy numbers; estimates the chance a popular medieval
  text went extinct at under 7%; VERIFIED, with the caveat that it assumes a
  constant death rate and was criticised (Declercq, Science 310, Dec 2005) for
  underestimating loss because destruction is episodic). Kestemont et al. 2022,
  Science 375, 765 (VERIFIED: Chao1 unseen-species estimator applied to
  works and copies; about 90% of medieval chivalric and heroic works lost,
  over 75% survival for Icelandic and Irish; loss depends on how EVEN the
  original production was across regions). Chao 1984 (lower bound on missed
  species from counts of singletons and doubletons) UNVERIFIED. Textual
  scholars' "Carolingian bottleneck" (most Latin classics survive through one
  or few 9th-century copies) is the same story without a formula.
- Form: each copy is a parent; copying adds children, loss kills. That is a
  birth-death / Galton-Watson process. Extinction probability from one copy is
  min(1, d/b) in the simple case; with lump losses (a library fire) the
  survivors' bottleneck decides the outcome. Chao1: unseen = f1^2 / (2 f2),
  where f1 = number of items seen once, f2 = seen twice.
- Touches: F3 (a cell is lost when all holders go) and F4 (copying while
  losses go on). The two lessons are (i) loss is dominated by a few episodic
  shocks, not a steady rate (this matches U6 exactly: all loss on the storm
  tick), and (ii) the survival of a cell depends on how EVENLY holders were
  spread, not total copies (matches U2 and the pile-up U1).
- In the mathematics or in words? Chao1 is real mathematics and applies
  directly. The branching extinction ratio d/b applies only with heavy
  assumptions; treat as words plus a threshold.
- Test (desk): run Chao1 on our results. For each layout, take the number of
  cells held by exactly R and R+1 holders (f1, f2 analogues) and see whether
  f_R^2 / (2 f_{R+1}) tracks the measured loss probability under a storm. This
  would be a cheap loss predictor needing only a census, not the full minimal
  holder sets that U2 used (r = 0.96). Needs data we already have.
- Confidence: plausible (the Chao1 test is cheap; direct claim on numbers is
  weak).

### C4. Constant escapement and hedging rules: "take only the surplus", and what staleness does to it (F1, F5)
- Field and source: fisheries and reservoir operation. Reed 1979, J. Environ.
  Econ. Manage. 6, 350 (under random recruitment the optimal harvest policy
  is constant escapement: take everything above a target stock S*, nothing
  below); Clark 1990, Mathematical Bioeconomics (text); Roughgarden and Smith
  1996, PNAS 93, 5078 ("Why fisheries collapse and what to do about it": when
  the stock estimate is noisy or old, constant escapement drives collapse,
  buffers are required); ICES/MSY harvest control rules with a trigger biomass
  below which the harvest rate is cut in proportion (the "ramp"); reservoir
  "hedging" rules (Bower, Hufschmidt and Reedy 1962; Draper and Lund 2004, J.
  Water Resour. Plan. Manage. 130, 303): release less than demand early, in
  proportion to storage, to avoid a large later deficit. ALL UNVERIFIED.
- Form: harvest H = max(0, B_est - S*) (escapement) versus H = a * (B_est -
  S*)+ with a < 1 (ramp/hedge). With delayed or noisy B_est, the loss is
  roughly proportional to staleness x harvest rate; ramp slope a is chosen so
  that the effective feedback gain stays below the stability limit
  (delayed-difference models: Deriso 1980, Schnute 1985).
- Touches: F1 and F5. "Leave if you see a surplus above R" is literally
  constant escapement with target R. The fishery literature has decades of
  evidence that this rule collapses stocks under stale assessment and that a
  proportional ramp plus a buffer above target repairs it.
- In the mathematics or in words? Mostly the same shape as the damped-leaving
  rule already in SUMMARY.md (Mitzenmacher, Even-Dar-Mansour). The new part
  is the buffer: target R plus a margin that grows with staleness x number of
  decision-makers, which is a different knob from leave-probability.
- Test (desk): add a margin m(L) = c * L * (leave rate) to the target (a
  holder leaves only if view shows R + m copies). Sweep c. Compare with
  damped leaving. Cheap on the simulator.
- Confidence: weak to plausible. The rule is already close to known ones; the
  evidence is a design argument, not a number.

## Near misses (one line each)

- Abrams and Strogatz 2003, Nature 424, 900 (language death): the fitted
  exponent about 1.3 > 1 is exactly the "growth faster than linear gives a
  giant" case of batch 1 C1; an empirical anchor for C1, no new mathematics.
- Zipf's law and Simon 1955 (Yule-Simon preferential growth): batch 1 and 2
  already cover heavy tails with a floor; nothing added.
- Seed banks and seed viability (Ellis and Roberts 1980 viability equation;
  FAO genebank standard: regenerate when germination falls to about 85% of
  initial): viability falls as a cumulative normal in time (increasing hazard),
  the OPPOSITE of the decreasing hazard in C2; so a refresh trigger on a
  measured threshold is right there but the "detect" step is the lag; weak.
- Svalbard-style safety duplication (one backup site per accession): a
  design anecdote, no distribution.
- Fisheries delayed-difference collapse: folded into C4.
- Blood-bank perishable inventory (Nahmias, Pierskalla and Roach) and donor
  no-shows: overbooking (Rothstein 1971; Lawrence) is "invite more than you
  need because some do not show"; a F4 analogue, but it is one-step expected
  value, no new law.
- Organ allocation (Su and Zenios): queue priority design; not our problem.
- Hospital surge and bed occupancy: Erlang loss (batch 5 queueing covers).
- Redundant clinical checks (independent double-check; Reason's Swiss cheese
  1990): diffusion of responsibility (Darley and Latane 1968) means each
  checker relaxes when others check; this IS the volunteer's dilemma of batch
  4 C3.
- Shift handover (I-PASS, Starmer 2014 NEJM): protocol, no formula.
- Earthquake Gutenberg-Richter b-value: size law that pairs with C1; on its
  own matches U1 only loosely (log-linear counts, not powers of two).
- Horton-Strahler and Tokunaga river-network laws: hierarchical ladders with
  fixed branching ratios; a loose echo of the power-of-two size ladder, no
  dynamics.
- Avalanche forecasting (Schweizer; danger scales): human judgement; nothing.
- Lanchester square law and combat attrition: concentration beats spread,
  squared; echo of "one giant wins" but no mechanism for our rule.
- Search theory (Koopman 1946): detection probability 1 - exp(-effort);
  independent searches multiply the miss rate; same as independent holders in
  F3, already known.
- Command redundancy and force reserves: doctrine, no formula.
- Convoy sizing (Blackett; Jacobs): losses fall with convoy size because
  escorts scale as perimeter not area, a square-cube law; unrelated to our
  problem.
- Humanitarian pre-positioning (stochastic facility location): near the set
  cover ground already known.
- Sports rotation and substitution timing: no theory of use.
- Delay-coupled oscillators and ensemble timing (Yeung and Strogatz 1999,
  PRL 82, 648; Chafe et al. 2004 on network music delay): coupling with delay
  slows the common tempo; F5 flavour but physics batch already has Kuramoto;
  weak.
- Replication in science (Ioannidis 2005; Button 2013; "how many replications"
  via Bayesian updating): the cost of adding independent confirmations; same
  shape as R but no distribution relevant to our numbers.
- Land registries, notaries, redundant record-keeping: legal convention, no
  mathematics.
- Institutions through collapses (monasteries, Irish and Byzantine copying):
  qualitative; subsumed in C3.

## Coverage list

- Medicine and public health: blood banks, organ allocation, bed surge,
  clinical double-checks, handover: nothing beyond near misses (overbooking,
  Swiss cheese).
- Agriculture and food: seed vaults, crop rotation, grain reserves: a refresh
  threshold (viability) near miss; crop rotation and grain reserves nothing.
- Fisheries: C4.
- Earth sciences: Omori/ETAS (C1), Gutenberg-Richter, river networks,
  avalanche: C1 only.
- Hydrology/reservoir rules: folded into C4 (hedging).
- Military science and OR: Lanchester, reserves, command redundancy, convoy
  sizing, search theory: nothing.
- Humanitarian logistics: nothing.
- Linguistics: Zipf, language death: near misses only.
- Manuscript transmission, stemmatics, survival of ancient texts: C3.
- Archives and library science: nothing beyond LOCKSS (batch 7); C3 covers
  survival models; no bit-preservation model beyond batch 7.
- Sports science: nothing.
- Music and acoustics: near miss only.
- Psychology and cognition: spacing and forgetting: C2.
- Philosophy of science / sociology of knowledge: replication: near miss.
- Law: registries, notaries: nothing.
- History of institutions: nothing beyond C3.

## Best next step

Run C1 first: fit a Hawkes process to the logged regrowth timestamps. It
needs no new simulation, gives a number (the branching ratio) that either
supports or kills "regrowth is self-exciting" for U4 and U1, and is the only
candidate here that could explain an unexplained number. C3's Chao1 census
predictor for U2/U6 is second, also cheap.
