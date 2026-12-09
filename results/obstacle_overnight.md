# Obstacle lanes overnight (N = 200, V6+V4, 40% killed at t = 2500; seeds 150..599, plus 0..149 for losses)

| arm | R | stored before kill | runs losing data (new) | all seeds | sector-ticks below 5 after kill (mean) | ticks until none below 5 (median; 90th pct) |
|---|---|---|---|---|---|---|
| none | 5 | 3,916 | 5/450 | 6/600 | 12,873 | 56; 80 |
| lanes | 6 | 3,684 | 18/450 | 21/600 | 18,084 | 87; 98 |

Losses over all 600 seeds: 6 vs 21 (Fisher exact, two-sided, p = 0.005); all
at the kill tick. Lanes stored 6% less (3,684 vs 3,916), so storage is not
perfectly matched, but recovery is also slower (below-5 exposure +40%,
median clear 87 vs 56 ticks). Verdict: lanes at R = 6 are worse on safety
and recovery than no lanes at R = 5 for about the same storage. Idea closed
for V6+V4 in this form.
