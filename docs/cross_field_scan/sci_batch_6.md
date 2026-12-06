# Wide search, batch 6: economics, finance, social and political science

Citations are from memory. Three were checked by web search (marked
"verified"); the rest are "unverified". Verdict first: one idea is worth a
desk test (C1, the formula behind the damped-leaving rule), one gives a
structural reading of U6 (C3), one says when slow forgiveness can pay (C4).
Nothing here explains U1, U2, U3, U4 or U5 on its own.

## Candidates

### C1. Global games: the "Laplacian belief" gives a leaving rule with the surplus-over-copies shape
- Source: Carlsson and van Damme 1993, Econometrica 61 (unverified); Morris and
  Shin 1998, American Economic Review 88 (unverified); Morris and Shin 2003,
  "Global games: theory and applications" (unverified). Companion result:
  Morris and Shin 2002, "Social value of public information", AER 92(5),
  1521-1534 (VERIFIED, including that its welfare claim is contested by
  Svensson 2006 and Angeletos-Pavan 2007).
- Form: each player sees a noisy private signal of a shared quantity and
  leaves if the signal passes a threshold. As the noise shrinks, the threshold
  is where the player believes the number of OTHER leavers is uniformly spread
  over 0..m-1 (the Laplacian property). A cell with m holders and target R,
  where leaving is safe only if at most (m - R) leave in total, then gives:
  chance my leaving is safe = (m - R)/m, which is exactly the (c - R)/c in the
  damped-leaving rule from the first scan. So the global-games result is a
  derivation of that number, and says the player should leave when
  (c - R)/c exceeds loss/(gain + loss), a threshold on surplus FRACTION, not on
  surplus.
- The 2002 result adds: when players reward matching each other, they put too
  much weight on the shared signal. Our shared stale board is that signal.
  Giving each player a different view (random age, random sample) is what
  makes the threshold rule safe; identical views make it herd.
- Touches: F1, F2, F5. Math or words: the Laplacian step is mathematics and
  matches the damped rule's number; the "unique equilibrium" claim needs
  noisy private signals that our players may not have.
- Test: in the simulator, replace "leave with probability (c - R)/c" by "leave
  iff (c - R)/c >= kappa" with each player's c read from its own stale view;
  sweep kappa and view-age spread; count racers and overshoot. Expect the
  deterministic rule to herd when ages are equal and work when spread.
- Confidence: plausible (derivation of an existing rule, not a new law).

### C2. Granovetter and Watts threshold cascades: "near-even or one giant" as a fixed-point jump (U1, U4)
- Source: Granovetter 1978, "Threshold models of collective behavior", Am. J.
  Sociology 83 (unverified); Watts 2002, "A simple model of global cascades
  on random networks", PNAS 99(9), 5766-5771 (VERIFIED).
- Form: each player acts once enough others have; the final size is the
  smallest fixed point of x = F(x), F the cumulative distribution of
  thresholds. Changing one player can move the outcome from tiny to total
  (Granovetter's 0,1,2,...,99 example: remove the 1 and only one acts). Near
  the critical setting, Watts shows cascade sizes are bimodal: mostly small,
  rarely global, with a power-law between.
- Touches: U1 (same rule, sometimes even, sometimes one giant; runs with 17
  regrowth events gave the giant), U4 weakly. With stale views, x(t+1) =
  F(x(t - L)), which is the delayed map in F5.
- Math or words: the fixed-point and bimodality are mathematics; whether our
  regrowth cascade has threshold form is a guess.
- Test: from existing run logs, plot the final top-10% share against the
  number of regrowth events across all runs. A cliff (not a smooth rise)
  supports a critical point; a smooth rise supports the drift/multiplicative
  ideas of batches 1-4. Cheap, uses data already held.
- Confidence: weak.

### C3. Ruin theory (Cramer-Lundberg, single big jump): why every loss is on the storm tick (U6) and how loss falls with extra copies (F3, F4)
- Source: Cramer 1930 and Lundberg 1903 (classic); Embrechts and
  Veraverbeke 1982, Insurance: Mathematics and Economics 1 (unverified);
  textbook: Asmussen and Albrecher, "Ruin Probabilities" (unverified).
- Form: surplus u (copies above R) rises steadily (repair, "premium") and
  drops at claim instants (failures). Ruin can only happen AT a claim, never
  during the rise. That is U6 as a structural fact, not a coincidence: repair
  only adds copies. With light-tailed claims, ruin chance is about
  C exp(-g u), g from the Lundberg equation. With heavy-tailed claims (a
  provider owning a Zipf-sized share of players) it is polynomial in u: ruin
  comes from ONE big claim, so extra copies help far less.
- Touches: U6 (explained by structure), F3 (shape of loss against R), F4.
- Math or words: the mathematics, once repair is mapped to premium. The
  mapping of cells to a single surplus process is rough, since cells share
  holders.
- Test: simulate loss against R (3 to 9) with equal provider sizes versus
  Zipf provider sizes; plot log(loss) against R. A straight line means
  exponential, a curve means polynomial. Desk-checkable.
- Confidence: plausible for U6 (but near trivial), weak for the tail claim.

### C4. Real options and learning: a wait before trusting a returned player only pays if waiting teaches something (F4, U3)
- Source: Dixit 1989, "Entry and exit decisions under uncertainty", J.
  Political Economy 97 (unverified); Dixit and Pindyck 1994, "Investment under
  Uncertainty" (unverified); Jovanovic 1982, "Selection and the evolution of
  industry", Econometrica 50 (unverified).
- Form: with a sunk cost K (re-fetch) and a running cost s (storage), there are
  two triggers with a gap between them; the gap exists only because the state
  moves randomly and waiting reveals information. If a player's on and off
  spells are exponential (memoryless), a player that has just returned is
  exactly as likely to leave again as any other, so waiting a delay D teaches
  nothing and the best D is 0 or infinity depending on whether K beats s times
  the mean spell. An intermediate D pays only if players differ in
  reliability (Bayesian learning, Jovanovic) or if on-spells are heavy-tailed
  (falling hazard).
- Touches: F4, U3 (cost grows faster than linearly in D, off the
  exp(delay/spell) curve).
- Math or words: mathematics for the memoryless claim; the heterogeneous case
  is a modelling choice.
- Test: in the on/off model, give every player the same f versus a spread of
  f (Beta). With equal f, check that cost per tick is linear in D (so best D
  is an end point). With a spread, check for an interior best D.
- Confidence: plausible.

### C5. Proportional rebate in threshold public goods: undo the overshoot by a random draw (F1, F2)
- Source: Marks and Croson 1998, "Alternative rebate rules in the provision of a
  threshold public good", J. Public Economics 67(2), 195-220 (VERIFIED, but the
  abstract says no-rebate gave MORE Nash outcomes in the lab, so the benefit is
  mixed); Bagnoli and Lipman 1989, Rev. Economic Studies 56 (unverified).
- Form: when contributions overshoot the threshold, the excess is returned in
  proportion. Mirror for us: when more than j players have announced leaving,
  each leaver stays with chance (excess / leavers).
- Touches: F1, F2. Words more than mathematics; it is a repair rule and U6
  says our losses happen at the storm instant, before any repair can act.
- Test: only useful for the non-storm overshoot (U4). Count rebounds with and
  without a "random rejoin" after a detected overshoot.
- Confidence: weak.

## Near misses (one line each)
- Diamond-Dybvig and sequential service (Green and Lin 2003): ordered
  withdrawals are V6's ordering of leavers; suspension of payment needs a
  gatekeeper we lack.
- Gennotte and Leland 1990 (unseen sellers read as news): same shape as
  unseen leavers, no formula to import.
- Brunnermeier and Pedersen 2009, Geanakoplos leverage cycles: loop-gain
  below 1 for stability, already in the traffic and control results.
- Bikhchandani, Hirshleifer and Welch 1992 cascades: players copy actions,
  ours read states; the "fresh public information breaks a cascade" lesson is
  Mitzenmacher again.
- Market-entry games (Rapoport; Erev and Rapoport 1998; Mankiw-Whinston
  excess entry): group entry tracks capacity by feedback learning, but El Farol
  and the minority game are already in batch 1; Binomial overshoot is batch 4 C3.
- Palfrey-Rosenthal turnout and pivotal-probability: same mathematics as the
  volunteer's dilemma in batch 4.
- Cobweb, hog cycle: excluded by the brief.
- Mankiw-Reis sticky information: an exponential information age gives a
  damped oscillator, always stable; fixed delay is not. Useful nuance for
  F5, already inside the batch 4 quasi-cycle and control results.
- Gibrat, Simon, Gabaix (reflecting barrier, Zipf exponent 1), Axtell: same
  family as batch 1 C2 and batch 3 C1; nothing new.
- Gabaix 2011 "granular" economy (a few giants dominate): suggests the
  effective number of holders 1/sum(share^2); not a cause of U2.
- Insurance pooling variance floor (Samuelson's fallacy, common shocks):
  same as batch 5 C4.
- Chance-constrained programming (Charnes-Cooper 1959), safety-first (Roy
  1952, Telser 1955): the overshoot rule is plain Binomial tails; nothing
  beyond batch 4 C3.
- Stock-flow matching (Coles and Smith 1998), urn-ball matching
  (Butters; Burdett, Shi and Wright 2001): the Poisson overshoot count again.
- Schelling segregation on a ring (Brandt et al. 2012; Barmpalias et al. 2014):
  cluster lengths in w, different mechanism, no link to block sizes.
- Landau 1969, Bendor 1985, Perrow and Sagan (redundancy, normal accidents):
  words only; the shirking-on-redundancy point is F1 restated.
- Ostrom design principles, capacity auctions, coalition formation: no
  formula to use.

## Coverage list
- Market entry/exit, excess entry, hysteresis, real options: C4, near misses.
- Bank runs, Diamond-Dybvig, global games: C1, near misses.
- Herding and cascades (BHW): near miss.
- Firm-size distributions, Gibrat, Simon, Zipf, Axtell: nothing new.
- Insurance, reinsurance, ruin, catastrophe: C3.
- Portfolio, fire sales, margin spirals: near misses.
- Public goods, provision points, rebates: C5.
- Auctions for capacity: nothing.
- Labour search and matching, Beveridge curve: near miss.
- Sociology, Granovetter, Schelling: C2, near miss.
- Political science, coalitions, turnout: near miss.
- Organisation theory, redundancy, normal accidents: near miss.
- Law and institutions, Ostrom: nothing.
- Added: sticky information (Mankiw-Reis), granular economy (Gabaix): near misses.
