# Numbers we have measured but cannot explain (pass 2 of the OpenAI screen)

Purpose: the Montgomery-Dyson route. Do not match stories. For each result
in the screened collection, write down the formula, distribution, constant,
threshold or scaling law it produces, then ask whether any of the numbers
below come out of it, whatever the result is about. Setting (for reading the
numbers only): a ring of 512 cells; N players each hold one aligned block of
2^k cells containing their home cell; blocks shrink by halving and grow by
doubling; every cell should be covered by at least R blocks.
Rules: A = the default (V6 + alongside); B = coordinated growth (V7);
F = the Fly rule. In U2, layout D = rule A's layout.

## U1. How block sizes are shared out (the pile-up)
- Simulator, N = 200, R = 5, default rule (rule A below): busiest 10% of players hold about
  90% of all cells held; median player holds 1 cell; busiest holds about
  499 of 512 (nearly everything).
- Real code, N = 50, R = 3, 6 runs of the default rule: busiest 10% hold
  22%, 23%, 35%, 37%, 72%, 74%; median player 4-32 cells; busiest 128-512.
  The two big pile-ups (72%, 74%) are runs with many regrowth events (17);
  the even runs have 1-13. Coordinated-growth rule (B), 5 runs: 18-27%
  every time, median 32, busiest 64-128, 0-2 regrowth events.
- Block sizes are always powers of two. The total stays near N_cells x R
  (1,668-1,873 against a floor of 1,536).
- Question: what distribution is this (heavy tail? two regimes?), and why does
  the same rule sometimes give a near-even split and sometimes one giant?
  The concentration appears only after a wave of regrowth (~90 s in), not
  during the first shrink.

## U2. Same storage, different loss
Two layouts with about the same total storage (4,260 vs 4,462 cells held,
R = 5, N = 200). Kill a random 40% of players: layout F loses some cell
completely in 5.5% of trials, layout D in 0.9%. Layout F has FEWER cells at
exactly R holders (32 vs 48). What predicts it: the number of distinct
minimal holder sets (r = 0.96 per run; Janson's inequality brackets it).
Unexplained: why rule F's dynamics produce more distinct holder sets.

## U3. Cost of slow forgiveness
Players are online 70% of the time, off-spells average 60 ticks; a returning
player is ignored for a further delay (uniform delay/4 .. delay). Mean number
of ignored-but-online players and the copying cost (re-fetch):

| delay | ignored players (of 200) | re-fetch, rule A | re-fetch, rule B | storage, rule A |
|---|---|---|---|---|
| 0 | 0 | 9,873 | 2,340 | 4,768 |
| 200 | 26.9 | 19,411 | 4,418 | 6,616 |
| 800 | 97.0 | 92,237 | 51,755 | 19,725 |

At 90% online the same delays give 10,135 / 16,107 / 37,872 (rule A).
Long off-spells (600 ticks) barely react to delay. Growth is faster than
linear in delay but does not fit exp(delay / spell). Is there a known law
(e.g. in effective online fraction 0.7 x (1 - ignored/200)) that gives these
ratios?

## U4. Overshoot when settling
Real code, N = 50: total held drops from 25,600 (everyone holds everything)
to 2,080 by 90 s, rebounds to 2,192 by 120 s, then settles at 1,873. Real
code, N = 12: 0-9 regrowth events per 30 s even with nothing failing. Is
there a known law for the size or count of these rebounds?

## U5. Time to settle
N = 50, 5 runs each: default rule 78-195 s (mean 137), rule B 92-124 s
(mean 102). Only one
network size so far, so no scaling law yet.

## U6. All losses on one tick
In storms where 40% die at once, every data loss in both rules happened at
the instant of the storm, and only in runs whose thinnest cell held exactly
R. Never during the repair afterwards.
