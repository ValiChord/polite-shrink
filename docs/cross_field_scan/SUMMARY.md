# Cross-field scan: summary (2026-12-04)

60 MSC branches in 6 batches (batch_1.md .. batch_6.md), one Sonnet helper at a
time, from memory, no web search. Citations unchecked until a candidate is
tested. Fingerprints: fingerprints.md.

## The one convergent idea: damped leaving

Three unrelated branches proposed the same rule independently:
- 47 operator theory: Chazan and Miranker 1969, asynchronous iteration
  converges under ANY delay if each update is a contraction (gentle enough)
- 60 queueing: Mitzenmacher 1998/2001, stale load boards make "pick the
  best" herd and do worse than random past a staleness threshold
- 91 game theory: Even-Dar and Mansour 2005; Berenbrink et al. 2006/07,
  concurrent selfish moves on one stale snapshot converge if each moves with
  probability proportional to its relative gain

Rule to test: a holder of a cell with c copies and target R leaves with
probability about (c - R) / c (expected leavers = surplus), possibly damped
further by staleness, instead of whenever its view shows a surplus.
Caveats: it cannot give a hard "never more than j" guarantee, so it would sit
in front of V6's safety re-check (deciding who announces), not replace it;
the Fly rule (already dominated) was also randomised, so the test must show
what this adds; claimed gains are fewer racers and less oscillation.

## Checks, not new rules (cheap, use existing data)

- Feller 1948 / Takacs dead-time counters (paralysable): the slow-return
  cost should grow exponentially, not linearly, in delay / on-spell length.
  Check against results/onoff_return.jsonl.
- M/G/infinity and Little's law: mean extra copies from flickering nodes
  = N r exp(-F/T) (T + D). Check against the same data.
- Janson 1990 inequality: loss chance from the layout alone; check against
  fly_frontier.jsonl.
- Random arc coverings (Shepp 1972, Janson 1986): storage price of no
  coordination at all, S(ln S + (R-1) ln ln S).
- Goles and Olivos 1981: synchronous threshold networks only have fixed
  points and 2-cycles.

## Weak or already covered

Levin-May, Hayes, Wright/Yorke delay bounds (same family as the traffic
results already tested); Besicovitch and laminar chains (V6 already orders
leavers); Smith predictor (the sim already knows its own actions);
equivariant branching (smooth systems, no safety content).

## Empty

Logic, algebra, algebraic geometry, category theory, K-theory, complex
analysis, PDE, differential geometry, algebraic topology, quantum theory,
relativity, astronomy, geophysics, mechanics, fluids, optics, thermodynamics,
statistics, information theory, control.
