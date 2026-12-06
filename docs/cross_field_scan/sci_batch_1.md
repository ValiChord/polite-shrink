# Wide search, batch 1: physics

All citations are from memory and UNVERIFIED (no web search used). Nothing
here is a firm match. The best material is for U1 (the pile-up); U2, U3 and U6
have nothing new from physics. Details are in the coverage list at the end.

## Candidates

### C1. Growth faster than linear in size gives one giant (runaway growth / gelation / nonlinear urn)
- Fields and sources: (a) coagulation theory, Smoluchowski equation, gelation
  when the growth kernel grows faster than linear (Leyvraz and Tschudi 1981,
  J. Phys. A 14, 3389; van Dongen and Ernst 1987; Aizenman and Bak 1979, Commun.
  Math. Phys. 65, for fragmentation + coalescence with conserved mass);
  (b) planet formation: "runaway growth" when accretion rate grows faster than
  linearly with mass, "orderly growth" when slower (Wetherill and Stewart 1989,
  Icarus; Kokubo and Ida 1996, Icarus 123); (c) probability: nonlinear Polya
  urn, one colour wins forever if the reinforcement exponent is above 1,
  colours coexist if it is 1 or below (Hill, Lane and Sudderth 1980, Ann.
  Probab. 8; Davis 1990, PTRF 84; Oliveira 2009). Status: unverified.
- Form: a block that "wins" the next growth event is picked with probability
  proportional to size^lambda. lambda > 1: one giant. lambda < 1: even spread.
  lambda = 1 is the marginal case (Yule-like, heavy tail, outcome very
  sensitive to how many events happen).
- Touches: U1 (two regimes from one rule), U5 weakly.
- Why it might be in the mathematics, not only words: our blocks are aligned
  and a hole in coverage can be filled by any block adjacent to it, so the
  chance a given block is the one that regrows plausibly scales with its size
  (about lambda = 1, the knife-edge). Fragmentation (halving) works against it,
  which is exactly the fragmentation-coalescence balance of Aizenman-Bak. The
  observation that 17 regrowth events gave a giant and 1-13 did not looks like a
  marginal case pushed over by event count.
- Desk test, no new runs needed if regrowth events are logged: for every
  regrowth event record which player regrew and its size at that moment; fit
  P(regrow) against size^lambda over all events. Prediction: lambda near 1 or
  above for rule A, clearly below 1 for rule B (coordinated growth picks by
  something other than adjacency). Then check that the giant share rises with
  the number of regrowth events (17 versus 1-13).
- Confidence: plausible.

### C2. Multiplicative process with a floor and a conserved total (power-law tail whose exponent is set by the "feeding" level)
- Sources: Kesten 1973, Acta Math. 131 (random multiplicative recursion with
  additive term gives power law); Levy and Solomon 1996, Int. J. Mod. Phys. C 7,
  595 (generalised Lotka-Volterra); Sornette and Cont 1997, J. Phys. I France 7,
  431 (multiplicative processes repelled from zero); Bouchaud and Mezard 2000,
  Physica A 282, 536 (wealth condensation, tail exponent mu = 1 + 2J/sigma^2).
  Unverified.
- Form: each size is multiplied by random factors (here x2 on regrowth, x1/2 on
  leaving), bounded below (1 cell), total roughly conserved (about R x 512).
  Stationary tail P(w) ~ w^-(1+mu). For mu < 1 the largest items hold most of
  the total ("condensation"); for mu > 2 shares are even; in between a few
  dominate.
- Touches: U1. A back-of-envelope number: "busiest 10% hold 90%" in a Pareto
  tail means mu close to 1, which is exactly the condensation edge. The even runs
  (22-37%) would be mu above 2, the giant runs (72-74%) mu at or below 1.
- Desk test: Hill estimator on block sizes at the end of each of the 6 real runs
  and the sim runs; then see whether mu moves with the regrowth count (more
  doubling noise sigma^2, smaller mu, giant). Cheap: only needs the existing
  block-size dumps. The caveat is the hard cap at 512 and a floor at 1, which
  truncate the tail; use the share of the top 10% rather than the exponent if
  the fit is poor.
- Confidence: plausible (the form fits, the mapping of "J" to our rules is
  guesswork).

### C3. Condensation in mass-transport and zero-range models
- Sources: Evans 2000, Braz. J. Phys. 30, 42; Majumdar, Evans and Zia 2005,
  PRL 94, 180601 "Nature of the condensate in mass transport models"; Evans and
  Hanney 2005, J. Phys. A 38, R195 (review). Unverified.
- Form: conserved total mass spread over N sites, mass moves by local rules with a
  rate depending on the site's current content. Above a critical density
  rho_c all excess mass piles into one site (a "condensate"); below it the
  distribution is a fixed, even, product-form distribution. Whether a critical
  density exists depends on the tail of the transfer rate.
- Touches: U1, and the "same rule, two regimes" puzzle. Here the conserved mass
  is "cells held per player", about 1,668 / 50 = 33 (real code) with rule A, and
  one condensate would be the "busiest holds 128-512".
- Weak point: our total is near-conserved (floor-pinned) not exactly conserved,
  and rule B (same mean density) is even, so the difference must lie in the
  transfer rule, not in density.
- Desk test: from logs, compute the fraction of total held in the largest block
  against total/N across runs and across N (sim N = 50, 100, 200, 400, R fixed).
  Condensation predicts a sharp rise of the largest-block share above a critical
  total/N and no change below it.
- Confidence: weak to plausible (C1 and C2 are the same observable seen from two
  sides; run one test, read all three).

### C4. Minority game and the El Farol bar (many deciders, one shared stale signal)
- Sources: Arthur 1994, American Economic Review 84(2), 406 (El Farol); Challet
  and Zhang 1997, Physica A 246, 407 (Minority Game); Savit, Manuca and Riolo
  1999, PRL 82, 2203 (phase transition in information); Challet, Marsili and
  Zecchina 2000, PRL 84, 1824 (replica solution); Marsili, Challet and Zecchina
  2000, Physica A 280, 522 (market impact: agents that discount their own effect
  remove the crowding). Unverified.
- Form: N agents each choose in or out; payoff only for being on the minority
  side; they all read the same public signal. Control parameter alpha =
  (distinct situations)/N. Below alpha_c about 0.34, agents crowd together on the
  same choice and the variance of the total is far above the "everyone tosses a
  coin" level (herding); above it it is near the coin-toss level. Coin toss gives
  variance N/4 per "one decision each".
- Touches: F1, F2, F5 (many agents who each see the same stale surplus and all
  leave). The coin-toss baseline is exactly what the probabilistic leave rule
  (c-R)/c would be.
- Match is in the mathematics only partly: we have no payoff learning, and
  coverage is a floor, not a balance. But the "benchmark = coin toss, herding =
  worse than coin toss, discount your own impact = fix" ladder is the same as
  what the first scan found in Mitzenmacher.
- Desk test: measure the variance of the number of simultaneous leavers per cell
  (per round) under rule A, the damped (c-R)/c rule, and a true Poisson/binomial
  draw. If rule A's variance is far above the binomial mean-matched variance, the
  herding regime is shown quantitatively, and the MG fix (leave with probability
  corrected for your own removal, c-1 versus c) is the one to test.
- Confidence: weak (shape, not numbers). Mostly a framing and a measuring stick.

### C5. Coarsening laws as a prediction for settling time vs network size
- Sources: Lifshitz and Slyozov 1961, J. Phys. Chem. Solids 19, 35; Wagner 1961
  (Ostwald ripening, domain size ~ t^(1/3) when the total is conserved);
  Allen and Cahn 1979, Acta Metall. 27, 1085 (domain size ~ t^(1/2) when not
  conserved); Bray 1994, Adv. Phys. 43, 357 (review). Unverified.
- Form: time to reach a final size L is t ~ L^z with z = 3 (conserved) or 2
  (not conserved); in 1D ring-like systems the final stage is dominated by the
  last few defects and run-to-run spread is large.
- Touches: U5 (settle time, one network size so far), U1 (ripening: big grow,
  small shrink to the floor, small die: median 1, busiest 499 is the end state of
  ripening), partly U4.
- Desk test: run the simulator at N = 25, 50, 100, 200 (same R), measure settle
  time, fit exponent z. Prediction 2 to 3 if it is coarsening; near 1 or log N if
  it is plain gossip-style spreading (the other likely answer).
- Confidence: weak.

### C6. Kovacs effect (non-monotone approach to the same final value)
- Sources: Kovacs 1963, Fortschr. Hochpolym.-Forsch. 3, 394; Josserand, Tkachenko,
  Mueth and Jaeger 2000, PRL 85, 3632 (granular memory); Prados and Brey 2010
  (granular gas Kovacs). Unverified.
- Form: a system with two relaxation timescales, pushed past equilibrium by a
  fast mode and then pulled back by a slow one, shows a hump or dip whose size is
  linear in the initial departure and whose time scales with the timescale ratio.
  Total(t) = A e^(-t/tau1) - B e^(-t/tau2) + C.
- Touches: U4 (2,080 then 2,192 then 1,873: shrink fast, regrowth slower).
- Desk test: fit a two-exponential to the total-held curve for several N and
  starting levels; check the overshoot size is linear in the starting departure.
  If it fits with plausible taus, U4 is just "fast shrink, slow regrowth", which
  is a description, not a law.
- Confidence: weak (probably a restatement).

## Near misses (one line each)

- Hutchinson / Wright delay equation (overshoot at gain x delay above 1/e,
  sustained oscillation above pi/2): already in the "known to us" list, same
  family as the traffic results.
- Kuramoto with delay (Yeung and Strogatz 1999, PRL 82, 648; Earl and Strogatz
  2003): delay can flip attractive coupling to repulsive via cos(omega tau); fits F5
  in words, but no formula for our counts.
- Pulse-coupled desynchronisation, splay states (Abbott and van Vreeswijk 1993;
  Degesys et al. 2007 DESYNC): engineering, goes to F2 spacing, no numbers.
- Abelian sandpile (Dhar 1990): order-independent because toppling is monotone;
  our leave is anti-monotone (one leaving removes others' right to leave), so
  the theorem does not apply. A token-per-surplus encoding is a design idea only.
- SOC avalanche sizes (BTW 1987; mean-field exponent 3/2) for "regrowth events
  with nothing failing" (U4, N = 12): only a heavy-tail check on event counts;
  no mechanism.
- Fibre bundle model (Daniels 1945; Pradhan, Hansen and Chakrabarti 2010, Rev.
  Mod. Phys. 82, 499): sudden load either arrests or runs away at once, which is
  the "all losses at the shock" shape (U6), but U6 already follows from simple
  arithmetic (shock kills 40%, cells with exactly R holders die with chance
  0.4^R); no new law.
- Watts 2002 threshold cascade (PNAS 99, 5766) and power-grid cascades (Motter and
  Lai 2002; Dobson-Carreras OPA): cascade window and heavy-tailed blackouts; fits
  F5/F3 in words, the mechanism (neighbours failing raise others' load) is the
  opposite sign to ours.
- Laser mode competition (Lamb): coexistence iff cross-saturation < self-
  saturation; the same winner-take-all criterion as Lotka-Volterra and C1, no new
  numbers.
- Kibble-Zurek (defect density vs quench rate): no analogue of a quench with a
  rate parameter we can vary.
- Trap model and glass ageing (Bouchaud 1992): heavy-tailed waiting times would
  need heavy-tailed off-spells; ours are exponential in the sim.
- Granular compaction, logarithmic relaxation (Knight et al. 1995, PRE 51, 3957)
  and the parking-lot / RSA models (Renyi 1958; Nowak et al. 1997): slow
  relaxation of density, but our settling is a few tens of seconds, not
  logarithmic.
- Vicsek flocking and giant number fluctuations (Vicsek 1995; Toner and Tu 1995):
  noise-driven first-order ordering; no counterpart to our quantities.
- Random-telegraph / blinking (power-law off-times, Kuno 2000): same two-state
  chain as F4; only matters if real off-spells are heavy-tailed.
- Branching-process view of re-fetch cascades (Harris 1963; total progeny
  1/(1-m)) for U3's faster-than-linear growth: needs a measured branching ratio m
  from the on/off sim; physics gives no new law over the Galton-Watson result.
- Plasma instabilities, nuclear shell filling, decay chains (Bateman), accretion
  and star-formation fragmentation (Salpeter): shape words only, except runaway
  growth which is C1.

## Coverage list

- Statistical mechanics, phase transitions: C2, C3 (condensation); Ising-type
  threshold dynamics only gives known results (already covered by Goles-Olivos).
- Condensed matter (magnetism, spin glasses, domain coarsening): C5; spin-glass
  REM freezing (Derrida) is the same form as C2 (mu < 1); nothing separate.
- Granular matter, jamming, sandpiles: compaction and sandpile near misses;
  nothing for the numbers.
- Self-organised criticality: near miss (U4 counts).
- Glasses and aging: C6 (Kovacs), trap model near miss.
- Percolation and fracture: fibre bundle near miss; percolation on holder sets
  is Janson territory, nothing new.
- Nucleation and coarsening (Ostwald ripening, LSW): C5 and C1.
- Synchronisation of oscillators (Kuramoto, fireflies): near misses only.
- Laser and mode competition: near miss.
- Plasma and fluid instabilities: nothing.
- Non-equilibrium and active matter (Vicsek flocking): nothing.
- Network physics (preferential attachment, cascades, power grids): C1 (linear
  preferential attachment as the marginal case), Watts and grid cascades near
  misses.
- Nuclear and particle physics (shell filling, decay chains): nothing.
- Astrophysics (accretion, star formation, fragmentation): runaway growth is C1;
  Salpeter power law near miss.
- Added: econophysics-style models inside statistical physics (minority game,
  wealth condensation): C4 and C2.
- Added: ageing in granular/glassy memory (Kovacs): C6.

## Best next step

One cheap run covers C1, C2 and C3: dump per-event regrowth logs and final
block sizes from the six real runs and the sim, fit "regrow probability vs size"
(lambda), the tail exponent and the top-10% share against regrowth count and
total/N. Nothing in this batch explains U2, U3 or U6.
