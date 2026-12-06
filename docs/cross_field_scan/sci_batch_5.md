# Wide search, batch 5: engineering and infrastructure

Citation status: from memory unless marked. Four were checked by web search
(titles, venues, the gist; not full text): Chen et al. 2000, Sterman 1989,
Sherbrooke 1968 / Palm's theorem, Powell 1992. "Verified" below means exactly
that: existence, venue and gist confirmed, formula details not read. Numbers
marked "my arithmetic" were worked out here from unexplained_numbers.md.
Overlap warning: batch 2 C3 (dead-time tuning, Smith-style in-flight
subtraction) and batch 2 C4 (proof-test interval, beta factor) already cover
parts of this territory; I say below where I add something.

## Candidates

### C1. Palm's theorem and base-stock sizing: the "ignored" count is a pipeline with a known law
- Field and sources: spare-parts logistics and inventory theory. Palm 1938
  (queueing theorem; unverified); Feeney and Sherbrooke 1966, Management Science
  12(5), 391-411 (generalisation, listing seen: verified); Sherbrooke 1968,
  METRIC, Operations Research 16(1), 122-141 (verified). Hadley and Whitin 1963
  (base-stock level = lead-time demand + safety stock; unverified).
- Form: if units fail as a Poisson stream at rate lambda and each spends a
  random time in repair/lag, the number in the pipeline is Poisson with mean
  lambda x E[lag], and the lag's SHAPE does not matter, only its mean
  (verified gist). Spares sizing then is a Poisson quantile: hold R plus the
  smallest s with P(Poisson(m) <= s) above target, m = lambda x (detect delay F
  + forgiveness delay D). Finite population (N = 200 players that each flicker)
  gives the binomial/Engset version of the same insensitivity.
- Touches: F4, U3 (and F1 as the "how many extra copies" rule).
- In the mathematics, not words. It is the full distribution behind Little's law
  (which is on the known list), including variance and tail, and the
  insensitivity claim is testable: uniform(delay/4, delay) and a fixed delay of
  the same mean should give the same ignored count.
- My arithmetic on U3 (rule A): multiply storage by the counted-present fraction
  f_c = (140 - ignored)/200. Delay 0: 4,768 x 0.700 = 3,338. Delay 200:
  6,616 x 0.5655 = 3,741. Delay 800: 19,725 x 0.215 = 4,241. Nearly constant
  (+27% over a 5x change in delay). So storage is close to K / f_c, an INVERSE
  law in the counted-present fraction (the same replication-factor-over-
  availability rule as in P2P storage provisioning), not exp(delay/spell). The
  blow-up at delay 800 is f_c falling toward zero, not an exponential. Re-fetch
  does not follow this (9,873 / 19,411 / 92,237 vs (0.7/f_c)^2 = 1 / 1.5 / 10.6
  times the first; the 800 point fits, the 200 point does not).
- Second reading (thinned renewal, my arithmetic, unchecked): only players whose
  off-spell outlasts the detection delay F ever get flagged, so ignored fraction
  of players = f x exp(-F/T_off) x (1 - E[exp(-D/T_on)]) for exponential spells.
  Needs the sim's actual F; if F is about 100 with T_off = 60, T_on = 140 this
  gives the right order (about 15 to 25 of 200 at delay 200).
- Desk test: from existing sim logs, (1) variance/mean of the ignored count
  against 1 (Poisson) or 1 - p (binomial); (2) swap uniform delay for a fixed
  delay of equal mean, same count expected; (3) refit storage against 1/f_c.
- Confidence: plausible to strong for U3 storage; nothing for re-fetch.

### C2. Inventory position, supply-line weight and the bullwhip variance formula
- Field and sources: supply chains. Sterman 1989, Management Science 35(3),
  321-339 (beer game; stock-management rule "order = expected demand + alpha x
  (desired stock - stock - beta x supply line)" with fitted beta well below 1:
  paper verified, the parameter values from memory, unverified). Chen, Drezner,
  Ryan and Simchi-Levi 2000, Management Science 46(3), 436-443 (verified; the
  bound Var(orders)/Var(demand) >= 1 + 2L/p + 2L^2/p^2 for lead time L and a
  p-period moving average is from memory, unverified). Lee, Padmanabhan, Whang
  1997, Management Science 43(4), 546-558 (shortage gaming; unverified).
  Hadley and Whitin 1963 (control "inventory position" = on hand + on order).
- Form: stable control needs beta = 1, meaning count what is already in flight.
  With beta < 1 the system overshoots and rings; the amplification per stage
  multiplies up a chain, and a longer averaging window p cuts it by about p^-1
  to p^-2. Shortage gaming: when supply looks short everyone orders extra, which
  is the same as every player regrowing on the same visible gap.
- Touches: F5, U4 (overshoot then rebound: 2,080 up to 2,192 then 1,873), F1.
- In the mathematics for the linear part. Our new fact: a growing block takes
  time to fetch, so a gap stays visible after others have already started to
  fill it. That is exactly the "supply line" in the rule. Overlap: batch 2 C3
  proposed subtracting in-flight LEAVES; this adds in-flight GROWS and gives a
  tested parameter (beta) and a published amplification form.
- Desk test: add "pending grows" to the displayed coverage (beta = 0, 0.34, 1)
  and plot the rebound size and the regrowth count. Prediction: rebound shrinks
  monotonically as beta rises to 1. Also measure Var(change in total held) over
  Var(failure inflow) against 1 + 2L/p + 2L^2/p^2 with p = how many past
  snapshots a player averages.
- Confidence: plausible.

### C3. Cold-load pickup and thermostat dephasing: why the rebound exists and how fast it dies
- Field and sources: power systems demand response. Ihara and Schweppe 1981,
  IEEE Trans. Power Apparatus and Systems 100(2) (physically based cold-load
  pickup); Malhame and Chong 1985, IEEE Trans. Automatic Control 30(9), 854-860
  (diffusion model of thermostat populations); Mortensen and Haggerty 1988, IEEE
  Trans. Power Systems 3(3); Callaway 2009, Energy Conversion and Management 50
  (all unverified).
- Form: N on/off units with cycle period P_i. A common shock (outage, setpoint
  step) puts them in phase; the aggregate then rings at the mean cycle with an
  envelope that decays as exp(-2 pi^2 (sigma/P)^2 (t/P)^2) for Gaussian period
  spread sigma (my arithmetic from the Gaussian characteristic function; the
  decay is Gaussian in time, not exponential). After one mean cycle the
  amplitude factor is 0.82 for coefficient of variation 0.1, 0.45 for 0.2, 0.17
  for 0.3. Peak size is set by how long the outage lasted (diversity lost).
- Touches: U4 (the rebound is a re-synchronisation echo of the all-shrink wave:
  it comes one regrowth cycle after the shrink, 90 s then 120 s), F5, F4 (a
  returning flicker group re-enters in phase).
- Mathematics fits; our units do not have fixed periods, so a renewal-theory
  version (damped renewal density, Blackwell) is the honest form.
- Desk test: log the time between a player's successive decisions; get sigma/P;
  predict the echo amplitude after one cycle; then add random jitter to decision
  times and check the echo falls as predicted. Utilities fix this exact problem
  by randomised or staged restart, which is the same remedy.
- Confidence: plausible for U4's rebound, weak for U4's counts at N = 12.

### C4. Assumption coverage: a floor on loss that more copies cannot lower
- Field and sources: dependable computing. Arnold 1973, IEEE Trans. Computers
  C-22 (coverage factor; unverified); Dugan and Trivedi 1989, IEEE Trans.
  Computers 38(6), 775-787 (unverified); Powell 1992, "Failure mode assumptions
  and assumption coverage", FTCS-22, 386-395 (verified, gist: dependability is
  bounded by the probability the failure assumption holds).
- Form: P(loss) ~ (independent term)^R-ish + (1 - c) x (rate of assumption
  violation), where c is coverage. Raising R kills the first term and leaves
  the second flat. Batch 2 C4 used a beta factor for groups failing; this is
  the same shape for DECISION errors: the assumption "nobody else leaves on my
  stale picture" fails with a probability that depends on the rule, not on R.
- Touches: U6, F1, F2.
- In the mathematics, simple.
- Desk test: loss rate against R = 3..8 for the default rule and the damped
  rule. If the damped rule's curve falls with R and the default flattens, the
  default has a coverage floor, and the floor height is the "double-leave on
  stale view" rate. Nothing else is needed.
- Confidence: plausible (a clean way to separate two loss terms).

### C5. Frequency control: droop, participation factors that sum to one, deadband
- Field and sources: power systems. Kundur 1994, Power System Stability and
  Control, chapters 9 and 11 (droop, AGC, participation factors); Anderson and
  Mirheydar 1990, IEEE Trans. Power Systems 5(3), 720 (low-order frequency
  response model); Sonmez and Ayasun 2016, IEEE Trans. Power Systems 31(1),
  829 (delay margin of PI load-frequency control) (all unverified).
- Form: many units react to one measured signal. Proportional droop alone
  shares the correction in proportion to 1/droop and leaves a steady offset;
  an integral term on the same signal in several units removes the offset but
  makes them fight unless participation factors alpha_i sum to exactly 1. A
  deadband in each governor creates ragged, non-simultaneous response and a
  known delay margin beyond which the loop rings.
- Touches: F5, F2. Our rule "leave with probability (c - R)/c" is a droop with
  participation factors summing to 1 in expectation; that is why it works, and
  the known failure (sum of factors above 1 from stale views) is the herding
  case. Mostly a confirmation and a vocabulary, plus the deadband idea (leave
  at surplus >= 2, rejoin at deficit >= 1 as a hysteresis band).
- In the mathematics partly; our decision is a threshold, not a gain.
- Desk test: sweep the sum of participation factors in the sim (factor x
  (c - R)/c with factor 0.5, 1, 1.5, 2) and a hysteresis gap; find where
  oscillation starts. This overlaps batch 2 C3's sweep, run them together.
- Confidence: weak.

### C6. Circular consecutive-k-out-of-n:F systems: exact loss probability and declumping
- Field and sources: reliability engineering. Chiang and Niu 1981, IEEE Trans.
  Reliability R-30, 87-89; Derman, Lieberman and Ross 1982, IEEE Trans.
  Reliability R-31, 57-63; Barbour, Holst and Janson 1992, Poisson
  Approximation (runs and clumping); Fu and Koutras 1994 (all unverified).
- Form: components on a ring, system fails if k neighbours in a row fail. Exact
  reliability by a short linear recursion or transfer matrix; the Poisson
  approximation must count RUNS of failures (mean n x (1-p) x p^k), not
  windows (n x p^k), because neighbouring windows overlap. Our blocks are
  intervals, so a cell's holder set and its neighbour's overlap heavily, and
  the union-style bound over distinct minimal holder sets overcounts by the
  clump size.
- Touches: F3, U2 (why two layouts of equal storage differ: clump size per
  layout, not only the count of holder sets).
- Close to Janson and Shepp, which are on the do-not-return list; the new part
  is the declumping factor and the exact transfer-matrix check.
- Desk test: for the two layouts (D and F), compute the mean number of
  failed-cell RUNS in a 40% kill, not the number of failed cells; predict the
  ratio 5.5% / 0.9%. Cheap: only needs holder sets and one Monte Carlo.
- Confidence: weak to plausible.

## Near misses (one line each)

- Under-frequency load-shed stages: staged thresholds with per-stage delay are a
  delayed integrator; same bound as batch 2 C3 and Hutchinson; no new number.
- Demand response payback in general: C3 covers it; no separate law.
- Two-state k-out-of-n with Markov repair lag (availability): closed forms are
  standard Markov balance; gives the f = on/(on + off) already used.
- Load-sharing k-out-of-n (Scheuer 1988, survivors fail faster): sign is the
  cascade sign, opposite to ours (same reason as Watts).
- TMR with scrubbing (FPGA, flight computers): failure needs two upsets inside
  one scrub interval, 3(lambda T)^2; the same formula as batch 2 C4.
- TTP/C reintegration, hybrid fault models (Thambidurai and Park 1988):
  re-admit a node only after a fixed number of correct rounds; a design rule
  with no formula for cost; it is the avionics form of F4's slow forgiveness.
- Byzantine voting in flight systems: N >= 3f + 1, already consensus (known).
- Bullwhip order batching and price fluctuation: causes, no new numbers.
- Phantom inventory (DeHoratius and Raman 2008, Management Science 54(4)):
  records wrong for a large share of items; an empirical size of stale-view
  error, no mechanism.
- (s,S) policy (Scarf 1960): band width grows with the fixed cost, roughly
  sqrt(2 K lambda / h); supports a wider hysteresis band when re-fetch is costly,
  idea only; folded into C5.
- Kanban versus CONWIP (Spearman, Woodruff, Hopp 1990, Int. J. Prod. Res.
  28(5)): capping the total in the system is steadier than local caps; a token
  idea, but tokens under stale views duplicate, so F2 is not solved.
- Kingman's VUT formula and Erlang-A/Halfin-Whitt square-root staffing (Halfin
  and Whitt 1981, Oper. Res. 29(3); Garnett, Mandelbaum, Reiman 2002):
  1/(1 - rho) delay and R + beta sqrt(R) safety; this is the CLT safety margin
  already implied by binomial copies; no new numbers.
- Retrial queues (Falin and Templeton 1997; Cohen 1957 repeated calls): load
  inflates by 1/(1 - r B); bistability under alternative routing (Akinpelu
  1984; Gibbens, Hunt, Kelly 1990) is a "same rule, two states" story for U1,
  but the feedback sign is overflow-hurts-others, and trunk reservation (the
  cure) has no counterpart here. Not matched.
- Bus bunching (Newell and Potts 1964; Daganzo 2009, Transp. Res. B 43(10)):
  positive feedback between spacing and load makes platoons; a loose U1 echo,
  no numbers.
- Ramp metering (ALINEA, Papageorgiou et al. 1991) and ground-delay programs
  (Richetta and Odoni 1993; Ball et al. 2003): integral control on a delayed
  count (tested family); GDP slot compression is gaming-under-reallocation, no
  formula to import.
- Railway interlocking (2oo3 degrade to 2oo2 then to safe state; Tyer's token
  for mutual exclusion): fail-safe-by-default and token mutex, both known or
  design patterns.
- Elevator group control: bunching again.
- Water hammer and gas line-pack: physical delay in the plant, not decision
  delay.

## Coverage list

- Power systems, primary/secondary frequency control: C5.
- Under-frequency load shedding stages and overshoot: near miss.
- Demand response rebound, cold-load pickup, thermostat resync: C3.
- Reliability, k-out-of-n and consecutive-k: C6 and near misses.
- Common-cause failure beyond beta: covered by batch 2 C4; C4 here is the
  decision-error cousin.
- Maintenance and spares provisioning: C1.
- Standby redundancy with switching delay, coverage: C4.
- Markov availability with repair lag: near miss (standard balance).
- Inventory (base-stock, (s,S), pipeline): C1, near miss.
- Bullwhip, supply-line misperception, phantom inventory: C2, near miss.
- Traffic, ATFM, ramp metering: near miss.
- Water and gas networks: nothing.
- Manufacturing kanban, CONWIP: near miss.
- Call-centre queueing, Halfin-Whitt, retrial: near misses.
- Spacecraft and avionics fault tolerance, TMR, reintegration: C4 and near
  misses.
- Railway signalling and interlocking: near miss.
- Elevators and dispatching: near miss.
- Added: structural reliability and radiation-hardened FPGA scrubbing: near miss.
- Added: bus and transit headway control: near miss.

## Best next step

Two cheap checks cover most of this: (a) from existing U3 logs, test the
storage x f_c constancy and the Poisson/insensitivity claim (C1); (b) one sweep
adding pending-grows to the visible coverage with beta in {0, 0.34, 1}, while
logging decision-time spread (C2 and C3 together).
