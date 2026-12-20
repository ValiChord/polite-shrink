# Faster cleanup after sleeping nodes return (simulator)

V6r+V4, R = 6, N = 100, 8 seeds; nodes online 70% of the time, mean offline spell 120 ticks, peers forget after 48; measured t >= 1000 to 3000. Stored includes asleep nodes; floor = 3072.

| cleanup | floor | stored (x floor) | below R online (sector-ticks) | no online holder | lost | copies made |
|---|---|---|---|---|---|---|
| base | 0.0 | 5,404 (1.76x) | 160,129 | 0 | 0 | 9,850 |
| base | 0.7 | 5,807 (1.89x) | 107,196 | 0 | 0 | 6,644 |
| fast2 | 0.0 | 5,009 (1.63x) | 213,596 | 0 | 0 | 9,138 |
| fast2 | 0.7 | 5,753 (1.87x) | 136,108 | 0 | 0 | 9,384 |
| fast1 | 0.0 | 4,669 (1.52x) | 265,860 | 0 | 0 | 9,954 |
| fast1 | 0.7 | 5,598 (1.82x) | 146,836 | 20 | 0 | 11,564 |

## Reading (20 Dec 2026)

Faster cleanup cuts storage only a little (1.76x to 1.52x the floor, about
-14%) and makes availability worse: sector-ticks with fewer than R = 6
holders *online* rise by 66% (160k to 266k), and with the floor on, a few
sectors briefly had no online holder. So it fails the "without making
things worse" test.

Why: the surplus is not waste. With nodes online 70% of the time, keeping
R online needs more than R holders in total. Binomial chance that at least
6 of k holders are online: k = 6: 12%; 8: 55%; 9: 73%; 10: 85%; 11: 92%;
12: 96%. So R = 6 online "most of the time" needs about 10-12 holders,
1.7-2x the R x 512 floor, which is what the rules already keep (1.76x). The
code test's 2.3x is in the same range. The "R x 512" floor assumes everyone
is always online.

So storage can only come down by changing what is promised:
- promise R copies *held* rather than R *online* (lazy repair: the same
  durability, less availability while nodes sleep), or
- erasure coding (same tolerance, far less storage; holders can't validate
  fragments), or
- a lower R where availability matters less.
The fair-share floor 0.7 reduces below-R time by about a third (107k vs
160k) at about 7% more storage.
