# The fruit-fly rule against V5 and V6 at N = 200 (P0 = 0.125)

Fly = V6's count rule, with the id ordering replaced by a rising announce probability, holding off while any racer is visible, and cancel-and-retry on collision. Scenarios and seeds as v6_study.py (920000+). 'settle' = ticks until the mean arc level comes within 0.5 of equilibrium (median). 95% intervals are exact.

Environment: Python 3.14.10, numpy 2.5.1.

## A. Standard scenarios

| scenario | rule | runs losing data | 95% CI | declared loss | time below R | eq. arc level | settle | sync cost | cancel rate |
|---|---|---|---|---|---|---|---|---|---|
| activation | **V5** | 0/48 | 0–7% | 2,686 | 18 | 2.23 | 842 | 2,988 | 9.5% |
| activation | **V6** | 0/48 | 0–7% | 0 | 0 | 1.17 | 1500 | 7,533 | 2.8% |
| activation | **Fly** | 0/48 | 0–7% | 0 | 0 | 1.17 | 1500 | 2,756 | 0.9% |
| storm | **V5** | 0/48 | 0–7% | 1,784 | 40 | 1.40 | 1500 | 7,145 | 7.4% |
| storm | **V6** | 1/48 | 0–11% | 384 | 2 | 1.30 | 1500 | 7,231 | 2.5% |
| storm | **Fly** | 0/48 | 0–7% | 0 | 12 | 0.76 | 1500 | 5,174 | 1.2% |
| flashcrowd | **V5** | 0/48 | 0–7% | 1,998 | 17 | 1.40 | 1500 | 3,093 | 9.0% |
| flashcrowd | **V6** | 0/48 | 0–7% | 0 | 0 | 0.80 | 1500 | 7,697 | 2.6% |
| flashcrowd | **Fly** | 0/48 | 0–7% | 0 | 0 | 0.73 | 1500 | 2,729 | 0.9% |
| churn | **V5** | 0/48 | 0–7% | 2,164 | 47 | 0.81 | 1500 | 8,952 | 7.6% |
| churn | **V6** | 0/48 | 0–7% | 0 | 10 | 0.82 | 1500 | 7,811 | 2.0% |
| churn | **Fly** | 0/48 | 0–7% | 0 | 16 | 0.63 | 1500 | 5,699 | 0.9% |

## B. Storm severity

| scenario | rule | runs losing data | 95% CI | declared loss | time below R | eq. arc level | settle | sync cost | cancel rate |
|---|---|---|---|---|---|---|---|---|---|
| storm30 | **V5** | 1/100 | 0–5% | 2,801 | 41 | 1.44 | 1500 | 7,247 | 7.4% |
| storm30 | **V6** | 1/100 | 0–5% | 384 | 3 | 1.15 | 1500 | 6,499 | 2.0% |
| storm30 | **Fly** | 0/100 | 0–4% | 0 | 10 | 0.81 | 1500 | 4,797 | 1.1% |
| storm40 | **V5** | 11/100 | 6–19% | 5,832 | 48 | 1.64 | 1500 | 8,089 | 7.0% |
| storm40 | **V6** | 0/100 | 0–4% | 0 | 5 | 1.10 | 1500 | 5,982 | 1.8% |
| storm40 | **Fly** | 6/100 | 2–13% | 1,837 | 16 | 0.92 | 1500 | 5,403 | 1.2% |

## C. Stress: storm 50%, death detection 192 ticks late

| scenario | rule | runs losing data | 95% CI | declared loss | time below R | eq. arc level | settle | sync cost | cancel rate |
|---|---|---|---|---|---|---|---|---|---|
| stress50_dl192 | **V5** | 35/72 | 37–61% | 112,264 | 211 | 1.85 | 1500 | 8,255 | 6.7% |
| stress50_dl192 | **V6** | 28/72 | 28–51% | 290,548 | 62 | 1.19 | 1500 | 7,342 | 1.2% |
| stress50_dl192 | **Fly** | 13/72 | 10–29% | 99,977 | 153 | 1.08 | 1500 | 5,968 | 1.4% |

