# Batch 4 (MSC 45, 46, 47, 49, 51-55, 57)

45 integral equations: nothing.
51 geometry: nothing.
53 differential geometry: nothing.
55 algebraic topology: nothing beyond the known Herlihy-Shavit line (nerve theorem gives no usable quantitative form for F1-F4).
57 manifolds and cell complexes: nothing.
(54 general topology is used in candidate 1; 52, 46/47, 49 in candidates 1-3.)

## Candidate 1. Minimal multiple coverings of a line or circle (52 / 54)

Branch: 52 convex and discrete geometry, with 54 (Lebesgue covering dimension, ply refinement).
Result: in the cover-decomposition literature (Pach 1980s; Pach-Palvolgyi-Toth survey, ca. 2013), a non-redundant k-fold cover of the line by intervals has bounded depth, about 2k. I am unsure of the exact constant. For 1-cover this is the Lebesgue ply-2 fact on a 1-dimensional space. The laminar (dyadic aligned) case is my own two-line derivation, so check it by hand. It is not a named theorem.
Fingerprint: F1, and it reduces F2 to a small special case.
Mapping: aligned blocks form a laminar family, so any two blocks are nested or disjoint. Take a chain of m blocks through a cell x. The smallest block in the chain is redundant as soon as m >= R+1, because every point of it already has >= m coverage. So a minimal R-cover has coverage exactly R everywhere, and surplus is always a sign of removable blocks, never of structure. Two disjoint redundant blocks can leave simultaneously without any interaction. The stale-view double-leave problem therefore lives only inside one nested chain, or between identical blocks (the F2 case). The conflict graph is a forest, not a general graph.
Prediction: change the leave rule to "leave only if redundant AND you are the smallest block in your stale-view chain (tie broken by player id)". Double-leave events from nested blocks should drop to zero, and only same-size same-position ties remain. Simulate against the current rule on identical churn. Expect fewer coverage dips below R at the same total length, with no extra messages.
False-match risk: the stale picture can be wrong about which block is smallest, since the small block may already have left or been replaced. The tie-break is only deterministic on a consistent view. It is also elementary and may just be a restatement of what the simulator already does.

## Candidate 2. Asynchronous (chaotic) iteration with delays: delay-independent convergence (46 / 47)

Branch: 47 operator theory, 46 functional analysis (contraction in sup-norm, Banach space).
Result: Chazan and Miranker 1969 "Chaotic relaxation" (Linear Algebra Appl.). Each component is updated from arbitrarily stale values of the others, with unbounded-but-finite delays. The iteration converges iff the spectral radius of |A| is < 1. El Tarazi 1982 and Bertsekas 1983 extend this to sup-norm contractions and "asynchronously contracting operators" (Uresin-Dubois 1990 is the discrete version). I am unsure of the exact page numbers.
Fingerprint: F5, and F1 as a delayed stale-view update rule.
Mapping: each controller updates its own coordinate (its block size) from a stale copy of everyone else's. The theorem says that if the joint reaction map is a sup-norm contraction (total gain < 1 per row), convergence holds for ANY delay pattern. The condition is on gain, not on delay length. This differs from Levin-May and Hayes, whose bounds are on gain times delay. So for a damped rule, stability should not need an estimate of L at all.
Prediction: add a gain cap, so that for a cell with c holders and target R the expected number of leavers is < 1 per stale-view round (leave probability p < 1/(c-R+1) rather than a fixed p). Sweep L from 1 to 100 steps. Oscillation amplitude should stay bounded and flat in L, while a fixed-p rule's amplitude grows with L. The cost is slower convergence, which should scale with 1/(1-gain).
False-match risk: the theorem needs a contraction, and the leave rule is a threshold (discontinuous) and nonmonotone, so it is not a contraction. Convergence to a fixed point may also be unattainable under churn, because the fixed point keeps moving.

## Candidate 3. Delay reduction for controls: Artstein reduction / Smith predictor (49)

Branch: 49 optimal control under delay.
Result: Smith 1957 (predictor); Artstein 1982 "Linear systems with delayed controls: a reduction" (IEEE Trans. Automat. Control). A delayed-input system is equivalent to a delay-free one if you track the controller's OWN in-flight actions. State is then x(t) plus the own actions of the last L steps. This is likely known to engineers, so it is a weak candidate.
Fingerprint: F5 and F1.
Mapping: in the stale picture, every player's own recent halve/double actions are missing from the aggregate it sees, so it double-counts its own departure effect. The reduction says to keep a ledger of your own unconfirmed actions and correct the stale view with it. This removes the self-induced part of the overshoot, although it cannot see other players' actions.
Prediction: add a per-player ledger of own pending departures and arrivals to the stale coverage count, so the local picture is stale only for others. Expect fewer oscillations from the same player re-acting (a player re-leaving or re-joining in the same stale window). Cross-player double-leaves are not affected, so a residual remains. Measure the split between self-caused and cross-caused dips.
False-match risk: if the simulator already counts own pending actions, this changes nothing. The theorem is also for linear systems with exact deterministic delay, while the problem has vanishing players and discrete ratchets.
