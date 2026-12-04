# Batch 3 (MSC 33, 34, 35, 37, 39, 40, 41, 42, 43, 44)

Empty branches
- 33 special functions: nothing.
- 35 PDE: nothing (Turing 1952 symmetry breaking and Cahn-Hilliard conserved mass are the nearest, but neither enforces "at most j" without shared state).
- 39 difference/functional equations: nothing new (Levin-May is already taken).
- 40 sequences and series: nothing.
- 41 approximations and expansions: nothing.
- 43 abstract harmonic analysis: nothing.
- 44 integral transforms: nothing. A Laplace transform of the two-state chain gives F4's numbers, but that is a calculation, not a theorem.
- F4 (hysteresis, slow forgiveness): I looked at Preisach / Krasnosel'skii-Pokrovskii hysteresis operators and at delayed loss of stability in slow-fast systems (Neishtadt 1987). Neither fits. Preisach memory is rate-independent (it depends only on the order of input extrema), but F4's F and D are fixed times, so the match breaks. Neishtadt's delay is a deterministic ramp effect that noise destroys. The closest real match is outside my branches: Feller 1948 and Takacs on counters with paralyzable dead time (renewal theory, MSC 60K). If a returned player must stay on for a full D before it is trusted, the trusted fraction falls like exp(-D / mean on-spell). That means compensation cost grows exponentially in D/T_on, not linearly. I would bet on that, but it belongs to another batch.

## Candidate 1: F2, symmetry breaking with equivariant bifurcation theory (branch 37, with 34K for delay)

Result: the equivariant branching lemma (Cicogna 1981; Vanderbauwhede 1982), applied to S_m acting on the standard m-1 dimensional representation. Its isotropy subgroups are S_j x S_(m-j), so there is a branch of solutions in which j identical cells split off from the other m-j. Related sources:
- Golubitsky, Stewart and Schaeffer, Singularities and Groups in Bifurcation Theory vol. II (1988).
- Ashwin and Swift, "The dynamics of n weakly coupled identical oscillators", J. Nonlinear Sci. 1992.
- Dias and Stewart, "Secondary bifurcation in systems with all-to-all coupling" (1999; year unsure).
- Wu, "Symmetric functional differential equations and neural networks with memory", Trans. AMS 1998, for the delay version.

Mapping: the m identical players are a fully symmetric all-to-all system. "j leave and m-j stay" is exactly the S_j x S_(m-j) branch. No leader is needed, because the symmetry is broken by the dynamics (noise or the first small asymmetry picks which j). Delay turns the stationary branch into a Hopf or rotating-wave branch (Wu's S_m-equivariant delay equations), which corresponds to the "endless back-off" failure.

Prediction: simulate m = 5 to 10 identical players, each leaving with a probability that falls with the delayed count of leavers. Equivariant theory says generic stable branches are the extreme splits (roughly 1 versus m-1; I am unsure of the exact stability statement). So the number leaving will settle at a fixed value set by the gain, not at j. Expect "more than j leave" overshoot once gain x delay passes the Hopf threshold, and an oscillating, nearly synchronous leave/return cycle beyond it. Expected fix: a gain below that threshold, or a hard cap that needs shared state.

False match: equivariant theory describes smooth deterministic mean-field dynamics. F2's players are discrete, can crash, and must meet a safety property ("never more than j") that bifurcation theory does not give. The theory predicts which splits appear and whether they are stable, not safety. I do not know a generic result that stable branch sizes equal j.

## Candidate 2: F5, Yorke / Wright 3/2 global-stability bound (branch 34K)

Result: Wright 1955 (J. reine angew. Math.; the equation x'(t) = -a x(t-1)(1+x(t))) and Yorke 1970 ("Asymptotic stability for one-dimensional differential-delay equations", J. Diff. Eq.). For negative feedback x' = -f(x(t-tau)) with slope at most a, every solution converges if a*tau <= 3/2. This is a global result for nonlinear, saturating feedback. Hayes's linear bound is pi/2, which is already in the list. Citation details are from memory.

Mapping: N controllers each change coverage in proportion to the delayed error, so the loop gain is a*tau with a = N x per-player gain. The known Hayes and Levin-May results are local or linear. Yorke's bound extends to saturating, clipped, or multiplicative rules ((1+x) is the multiplicative case, "grow in proportion to size"), with a single constant 3/2. The remaining gap between 3/2 and pi/2 is where behaviour is rule-shape-dependent.

Prediction: use a saturating (clipped) reaction rule and a multiplicative one. Sweep N x gain x L. Expect convergence to R for every starting state below about 1.5 and sustained oscillation beyond about pi/2. Between them, multiplicative rules should show slow or long transients and oscillation sooner than clipped rules.

False match: this is a one-dimensional smooth model. F1's discrete aligned blocks, integer R, and independent random timing are not covered. It is also close to the already-known Hayes result, so it adds a nonlinear constant, not a new idea. I would bet on it only as a sanity check on rule shape.

(Third candidate withheld on purpose. The Margulis-Russo lemma and Friedgut-Kalai sharp thresholds, branch 42, apply to F3, but F3's loss events are explicit union bounds, so I would not bet on them.)
