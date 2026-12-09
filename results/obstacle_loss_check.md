# Obstacle lanes, data loss at N = 200 (V6+V4, R = 5, 40% killed at t = 2500)

New seeds 30..149; 'all' adds seeds 0..29 from obstacle_doors.jsonl (loss only).

| lanes | door | runs losing data, new seeds | at kill / later | thinnest range at R before kill (runs) | all seeds |
|---|---|---|---|---|---|
| 1 | - | 1/120 | 1 / 0 | 83 | 1/150 |
| 4 | shrink | 6/120 | 6 / 0 | 106 | 10/150 |
| 4 | both | 11/120 | 11 / 0 | 117 | 15/150 |

All 26 losses on new and old seeds happened at the kill tick, in runs whose
thinnest range sat at exactly R. Given a range at R, a loss followed in
1/83 runs without lanes, 6/106 with shrink-door lanes, 11/117 with both.
Lanes remove the pile-up, and the piled-up near-full-arc nodes were acting
as spare copies of every range: lanes store about 20% less (obstacle_doors:
3,090-3,544 vs 3,846 at N = 200) and more ranges sit at exactly R. So the
storage saving is largely insurance given up, not a free gain; compare at
equal storage before drawing conclusions (cf. unexplained_numbers.md U2).
