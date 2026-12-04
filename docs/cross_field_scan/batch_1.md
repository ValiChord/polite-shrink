# Batch 1 (MSC 03, 05, 06, 08, 11, 12, 13, 14, 15, 16)

03 logic: nothing.
06 order/lattices: nothing (laminar/dyadic block families give integral covering LPs, Edmonds-Giles 1977, but that only gives the static optimum, not stale-view behaviour).
08 general algebraic systems: nothing.
11 number theory: nothing (Erdos covering systems need distinct moduli, no multiplicity-R result that transfers).
13 commutative algebra: nothing.
14 algebraic geometry: nothing.
16 associative rings: nothing.
05 combinatorics: one candidate (A), nothing else I would bet on (F2 has no combinatorial theorem beyond the mutual-inclusion work already known).
12 field theory / 15 linear algebra: one candidate (B), which really lives in difference equations (MSC 39) but is proved by locating polynomial zeros (12/26C10). Flagged as off-branch.

## Candidate A. Janson's inequality plus Harris/Kleitman (branch 05, probabilistic combinatorics)
Source: Harris 1960 and Kleitman 1966 (positive correlation of monotone events); Janson 1990 ("Poisson approximation for large deviations", Random Structures and Algorithms; Janson-Luczak-Rucinski 1990 form). Fairly sure of the citations.
Fingerprint: F3.
Mapping: the random set is the set of vanished players (or vanished providers, independent). Each cell c has a holder set H_c; event B_c = "all of H_c vanish". "Only minimal holder sets matter" is exactly the setting of Janson: P(no B_c occurs) lies between prod(1 - q^|H_c|) (Harris, lower bound) and exp(-mu + Delta/2) (Janson, upper bound), where mu = sum_c q^|H_c| and Delta = sum over pairs of cells with overlapping holder sets of q^|H_c union H_d|. So the chance of losing some cell is about 1 - exp(-mu) with an explicit correction that depends only on how much holder sets overlap, and provider groups just replace players by providers in H_c.
Prediction: for a given layout, simulated P(some cell lost) should satisfy 1 - exp(-mu + Delta/2) <= P(loss) <= 1 - prod(1 - q^|H_c|), and at equal storage (equal mu) the layout with larger Delta (holder sets clustered, shared among adjacent cells) should show a lower loss probability but a larger loss when it happens. A simulator can check that these formulas predict the loss probability of any proposed layout to within a few percent for q up to about 0.3, with no Monte Carlo needed.
False-match risk: this is the same effect copysets (Cidon 2013) exploit, so it is a quantitative tool for a known idea, not a new mechanism. Janson's bound degrades when q^|H| is not small (heavy loss), which is the interesting regime.

## Candidate B. Stability threshold of a delayed integrator (Levin and May 1976, via Schur-Cohn zero location)
Source: Levin and May, "A note on difference-delay equations", Theoretical Population Biology 1976 (unsure of exact pages). Result: x_{t+1} = x_t - a x_{t-k} is asymptotically stable iff 0 < a < 2 cos(k pi / (2k+1)) = 2 sin(pi / (2(2k+1))), roughly pi/(2k+1) for large k. Proof is that z^(k+1) - z^k + a has all roots inside the unit circle exactly under that bound.
Fingerprint: F5 (also F1's overshoot).
Mapping: x_t is the coverage excess over R in a region; each of N players corrects a fraction g of what it sees, with view age L steps. All N corrections hit the same aggregate, so the loop gain is a = N g and k = L. Stable (no growing synchronised oscillation) iff N g < about pi/(2L+1). Each player's gain should therefore scale as 1/(N L), not be a constant.
Prediction: in a simulator with N players each adjusting by fraction g of the observed deficit with delay L, oscillation should begin at N g = 2 sin(pi/(2(2L+1))) (e.g. N g = 1 for L=1, about 0.52 for L=2, about 0.31 for L=4). A rule where players set g = c/(N_est L) with c < pi should remove overshoot without any coordination, and cost only a convergence time proportional to N L g^-1 ~ L^2-ish.
False-match risk: the theorem is for linear, synchronous, equal-delay, equal-gain updates. Real players act at random times (this acts like extra effective delay and noise), blocks move in powers of two (a dead zone around R, so limit cycles can appear below the threshold), and N must be estimated locally. Close to TCP/road-traffic control-theory results you already tested, so the novelty is only the exact constant.

No third candidate that I would bet on.
