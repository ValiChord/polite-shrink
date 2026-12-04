# Batch 2 (MSC 17, 18, 19, 20, 22, 26, 28, 30, 31, 32)

17 nonassociative rings: nothing.
18 category theory: nothing.
19 K-theory: nothing.
20 group theory: nothing that I would bet on (Neumann 1954 / Tomkinson 1987 irredundant coset covers bound the index by a function of the number of cosets, but for aligned dyadic blocks the bound is far weaker than the trivial laminar one; no staleness content).
22 topological groups: nothing (Ornstein-Weiss 1987 quasi-tiling by Folner sets of several scales is a multi-scale covering, but it gives asymptotic density 1-eps, not R-fold cover or removal behaviour).
26 real functions: nothing.
28 measure and integration: one candidate (below).
30 complex functions: only Hayes 1950 (x'(t) = -a x(t-tau) is stable iff a*tau < pi/2, proved by locating roots of z + a e^{-z tau}). This is the continuous-time twin of the Levin-May bound already found for F5, so I am not counting it as new.
31 potential theory: nothing.
32 several complex variables: nothing.

## Candidate 1: Besicovitch covering theorem, one-dimensional case (measure/real analysis)

- Branch: 28 (also 26). Result: Besicovitch 1945 (Proc. Camb. Phil. Soc., "A general form of the covering principle and relative differentiation of additive functions"; 1D case is older, Vitali/Besicovitch 1920s-40s). Any family of intervals covering a set contains a subcover in which each point lies in at most 2 intervals. The R-fold version (any minimal R-fold cover by intervals has depth at most 2R-1) is a standard corollary; I am unsure of its exact citation and derived it myself, so treat it as unverified.
- Fingerprint: F1 (and F2 as the "who may leave" question).
- Mapping: players are intervals, cells are points, "I can leave" is "my interval is redundant". The theorem says that a cover where every interval is irredundant (each has a private point) has bounded overlap. That bounds how far above R coverage can sit once everyone who can leave has left. It also says how many simultaneous leavers a stale view can produce: in a minimal state, no one can leave. In a non-minimal state with excess e at a point, up to e players can see "R+1 or more" at once, so the staleness damage at a cell is capped by the excess there.
- Dyadic special case (my own derivation, easy to check): blocks that contain a given cell are nested, so they form a chain. In a cover where every block has a private cell, the chain over any cell has length at most R (the smallest block's private cell lies in every larger one, so chain length is at most that cell's coverage, which equals R there). So with aligned blocks, an irredundant R-cover has coverage exactly R at every cell. The 2R-1 slack of the general interval case disappears.
- Prediction for a simulator: with halving/doubling aligned blocks and a rule "leave only if every cell in my block is covered more than R times", every state with no leavable player has coverage exactly R everywhere, never R+1 or more. Hence any remaining excess in a long run must be held by players who are still leavable but have not yet acted (staleness), not by a stuck equilibrium. Excess at steady state, measured with L=0, should be exactly 0 (modulo block-granularity: a block cannot halve if its non-home half is thin, and the home half then stays). Check that the steady-state histogram of coverage has no mass above R when L=0, and mass above R only from stale actors when L>0.
- Strongest reason it is false: this is a restatement of a pruning fact about covers, not a theorem about dynamics. The "halve but keep the home half" rule is not "drop the whole interval", so the irredundant-implies-bounded-overlap argument does not directly apply. Coverage can sit above R at fixed points because a block cannot halve without exposing a cell. The dyadic derivation therefore only holds for whole-block removal. Also trivial: a simulator will show it immediately and it gives no new rule.

## Honest summary

One weak candidate; the rest is empty. In these ten branches nothing proven maps onto F2, F3 or F4, and I would not bet on any further match. I looked specifically for a theorem in potential theory (random walks, electrical networks) matching F4's slow forgiveness, and for a measure-theoretic result on correlated loss for F3 (beyond the Harris/Kleitman/Janson family already found), and found none that I can state precisely.
