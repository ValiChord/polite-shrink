# Superseded check: four results (scan of 4 Dec 2026, 10 standard searches, no page fetched)

**Headline: no change for (a) or (b). No newer paper found that studies rule (b), probabilistic drop with probability (c-R)/c, under stale views and crashes.** The search snippets mention nothing like it. Absence from ten searches is not proof, but the closest hits (below) do not do it.

## 1. Janson inequality (for (a))
- Citation: Janson 1990 is "Poisson approximation for large deviations", Random Structures & Algorithms 1. JLR 1990 is the Random Graphs '87 volume. I did not look at either page; this part is from memory and unverified.
- Riordan & Warnke, "The Janson inequalities for general up-sets", arXiv 1203.1024 (v2 April 2013). Journal given as Random Structures & Algorithms 2015; secondary sources cite it as 2015, but I did not see the journal page. It extends Janson's lower-tail bounds from principal up-sets (all "these k nodes all fail" events) to arbitrary up-sets. It needs only positive correlation (Harris). Useful: it covers any monotone loss event.
- Janson & Warnke, "The lower tail: Poisson approximation revisited", arXiv 1406.1248 (Random Structures & Algorithms, 2016). It sharpens lower-tail bounds with a dependence parameter and is near-optimal when the count is roughly Poisson (weak dependence). The snippets do not say how it behaves when individual probabilities are large. Unresolved.
- Janson 1998 on Suen's inequality (sj121): a dependency-graph bound with weaker assumptions, P(S=0) <= exp(-mu^2/max(32 Delta, 48 Delta0, 4 mu)). Only for the "no event holds" tail.
- Not found: any Janson-type result for group or provider-correlated failures, or one built for heavy loss.
- Verdict for (a): **no change.** Janson tells you the chance that no sector is wiped out is small (Poisson-like). It is not tight when losses are heavy. For correlated failures, model providers as the units that die (one up-set event per provider pattern), which Riordan-Warnke already allows, or use the copyset literature (Cidon et al., USENIX ATC 2013), which estimates loss from the layout by combinatorics and simulation, not by a sharper Janson. Worth borrowing as a framing; it is not a newer version of the inequality.

## 2. Mitzenmacher, stale information
- Citation: "How useful is old information?", IEEE Trans. Parallel and Distributed Systems 11(1), 6-20, 2000 (per the author's abstract page and IEEE listing). Earlier DEC SRC Technical Note 1998-002. Your "SPAA 1998" is not what I found; I could not confirm a SPAA paper. Possible 2000/2001 discrepancy: the search says January 2000; I did not check the issue date.
- Later work found: Alistarh et al., "Distributionally Linearizable Data Structures" (arXiv 1804.01018, SPAA 2018): concurrent two-choice with stale data skews distribution. A 2026 preprint (arXiv 2601.10874) on stale or noisy queue depths in d-choice allocation. Both are about load placement, not drops. Neither adds crashes. Neither concerns mistakes that do not self-correct.
- Verdict: **no change.** Mitzenmacher's lesson (all deciders acting on the same snapshot herd) is the reason for randomising (b). Nothing newer supersedes it. Mitzenmacher also found that randomising the information age removes the herding; that is supporting, not new.

## 3. Even-Dar & Mansour; Berenbrink et al.
- Confirmed: Even-Dar & Mansour, "Fast convergence of selfish rerouting", SODA 2005 (O(log log n + log m) expected stages, parallel links). Berenbrink, Friedetzky, Goldberg, Goldberg, Hu, Martin, "Distributed selfish load balancing": SODA 2006, SIAM J. Computing 37(4), 1163-1181, 2007.
- Newer:
  - Ackermann, Berenbrink, Fischer, Hoefer, "Concurrent imitation dynamics in congestion games" (PODC 2009, from the title and snippet only; venue unverified): concurrent moves with convergence logarithmic in the number of agents.
  - Hoefer & Sauerwald, "Threshold load balancing with weighted tasks" (arXiv 1306.1402; the snippet describes threshold protocols, logarithmic rounds). A threshold is the nearest thing to a hard cap, but it caps load, not a floor.
  - Fischer & Vöcking: rerouting on obsolete latency information. Relevant to staleness; I did not verify venue or results.
  - Krall et al. and Pietrabissa & Ricciardi Celsi (2019): delay causes oscillation past a bifurcation point; in the routing setting only.
- Not found: any concurrent-migration result with both stale information and a hard never-violate floor, or with crashes.
- Verdict: **no change.** These analyse convergence of selfish moves. Your rule is a conservation rule (expected drops = surplus) and the floor R is guarded by a different argument (the probability of overshoot below R). Their rates do not transfer.

## 4. Chazan & Miranker; Bertsekas / Tsitsiklis
- Citation correction: "Chaotic relaxation", **Linear Algebra and its Applications 2(2), 1969** (not JACM). Confirmed through the MaRDI record. Linear systems only; nonlinear has no necessary conditions.
- Newer: Tsitsiklis, Bertsekas & Athans 1986 and Bertsekas & Tsitsiklis 1989 book (totally and partially asynchronous); Tsitsiklis 1989 (asynchronous stability); Frommer & Szyld 2000 survey; Uresin & Dubois (asynchronously contracting operators), used in "Dynamic Asynchronous Iterations" (arXiv 2012.01686). A 2026 arXiv preprint (2605.28426) on fault tolerance of accelerated asynchronous fixed-point iterations notes that non-smooth operators (Bellman max) violate the regularity assumptions of existing analyses, so it flags that gap as open. It injects delay, not crashes. A 2023 arXiv paper (2312.14715) shows an asynchronous Schur solver surviving node failures, a linear case.
- Verdict: **no change.** The contraction-with-delays theory covers stale views. Threshold updates and crashes are, per that 2026 preprint, an open gap, not a solved one. Do not claim the theory covers rule (b).

## Could not verify
- Journal page for Riordan-Warnke; Janson 1990 and JLR 1990 details; whether Mitzenmacher's journal year is 2000 or 2001; venues for Ackermann et al. and Fischer-Vöcking; the behaviour of Janson-Warnke when probabilities are not small.
- Searches did not find a paper on rule (b). A reader-facing claim of novelty would need a further targeted search (distributed garbage collection, probabilistic over-replication removal) in the systems literature, which these searches barely touched.
