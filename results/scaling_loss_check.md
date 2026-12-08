# Data loss in the scaling runs (2026-12-08)

Source: results/scaling_v6v7.jsonl (40% killed at t = 2500; R = 5; ring 512;
clamp 2; 20 seeds per N; N = 12-400; both rules with V4). Traced with a
read-only replay of each losing seed.

| rule | runs with a sector at no holder | at the kill tick | after the kill |
|---|---|---|---|
| V6+V4 | 2/120 | 1 (N = 100, 77 sectors) | 1 (N = 100, 26 sectors, 7 ticks after) |
| V7+V4 | 8/120 | 8 (3-64 sectors) | 0 |

At the kill tick: the random 40% included every holder of a range; no rule
can save that, only more copies beforehand.

After the kill (V6+V4, N = 100, seed 920005): three survivors shrank in the 7
ticks after the kill, each acting on a view 22-24 ticks old that showed 6-10
copies of its block while only 1-3 were alive. The last (agent 55, t + 7,
full ring to half) held the only live copy of 26 sectors. This is the
stale-view race the shrink rule guards against (fingerprints F1), triggered
by a die-off inside the view lag.

README check: the V6 figures in the README's comparison table (12-29 copies
per range, 0/24 storm loss, busiest 10% hold 69%) are for plain V6
(results/v7_summary_C8.md). The kitsune2 fork runs V6 with
`announce_alongside` on by default, which in the same table is V6+alongside:
7.1-8.0 copies per range, storm 0/24 loss but worst floor 2, busiest 10%
hold 92%.
