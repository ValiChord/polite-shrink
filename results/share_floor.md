# Fair-share floor, in the simulator

Floor = FRAC x ring x R / visible nodes; FRAC 0 = today's rule. 4 seeds per cell.

## No deaths, every node starting full (t = 2400)

| N | rule | FRAC | busiest 10% hold | median node | stored | copies made | sector-ticks below R | sector-ticks with no copy |
|---|---|---|---|---|---|---|---|---|
| 50 | V6+V4 R5 | 0.0 | 72% | 6 | 3,119 | 8,082 | 0 | 0 |
| 50 | V6+V4 R5 | 0.5 | 51% | 32 | 3,888 | 13,688 | 0 | 0 |
| 50 | V6+V4 R5 | 1.0 | 15% | 64 | 3,520 | 2,352 | 0 | 0 |
| 50 | V6r+V4 R6 | 0.0 | 20% | 64 | 3,227 | 0 | 0 | 0 |
| 50 | V6r+V4 R6 | 0.5 | 20% | 64 | 3,256 | 0 | 0 | 0 |
| 50 | V6r+V4 R6 | 1.0 | 16% | 64 | 3,616 | 0 | 0 | 0 |
| 100 | V6+V4 R5 | 0.0 | 87% | 1 | 3,498 | 13,483 | 0 | 0 |
| 100 | V6+V4 R5 | 0.5 | 64% | 16 | 4,284 | 13,084 | 0 | 0 |
| 100 | V6+V4 R5 | 1.0 | 20% | 32 | 3,664 | 3,096 | 0 | 0 |
| 100 | V6r+V4 R6 | 0.0 | 29% | 32 | 3,280 | 0 | 0 | 0 |
| 100 | V6r+V4 R6 | 0.5 | 27% | 24 | 3,424 | 0 | 0 | 0 |
| 100 | V6r+V4 R6 | 1.0 | 20% | 32 | 3,752 | 0 | 0 | 0 |
| 200 | V6+V4 R5 | 0.0 | 93% | 1 | 3,672 | 13,086 | 0 | 0 |
| 200 | V6+V4 R5 | 0.5 | 63% | 8 | 3,890 | 10,316 | 0 | 0 |
| 200 | V6+V4 R5 | 1.0 | 19% | 16 | 3,536 | 864 | 0 | 0 |
| 200 | V6r+V4 R6 | 0.0 | 30% | 16 | 3,319 | 0 | 0 | 0 |
| 200 | V6r+V4 R6 | 0.5 | 28% | 8 | 3,458 | 0 | 0 | 0 |
| 200 | V6r+V4 R6 | 1.0 | 21% | 16 | 3,736 | 0 | 0 | 0 |

## Scenarios (N = 200; three_rules.py worlds)

| scenario | rule | FRAC | runs losing data | sector-ticks below 5 | stored before / peak / end | copied after event |
|---|---|---|---|---|---|---|
| late24 | V6+V4 R5 | 0.0 | 0/4 | 14,841 | 4,136 / 4,372 / 3,343 | 4,408 |
| late24 | V6+V4 R5 | 0.5 | 0/4 | 11,054 | 4,046 / 4,724 / 3,666 | 2,512 |
| late24 | V6+V4 R5 | 1.0 | 0/4 | 9,304 | 3,708 / 4,188 / 3,616 | 1,936 |
| late24 | V6r+V4 R6 | 0.0 | 0/4 | 13,189 | 3,352 / 6,829 / 3,524 | 4,466 |
| late24 | V6r+V4 R6 | 0.5 | 0/4 | 11,550 | 3,436 / 5,896 / 3,620 | 3,482 |
| late24 | V6r+V4 R6 | 1.0 | 0/4 | 8,740 | 3,840 / 5,012 / 3,940 | 2,304 |
| churn | V6+V4 R5 | 0.0 | 0/4 | 17,823 | 5,016 / 6,170 / 3,666 | 18,754 |
| churn | V6+V4 R5 | 0.5 | 0/4 | 7,903 | 4,414 / 5,082 / 3,380 | 9,040 |
| churn | V6+V4 R5 | 1.0 | 0/4 | 8,331 | 3,712 / 4,938 / 3,672 | 10,333 |
| churn | V6r+V4 R6 | 0.0 | 0/4 | 360 | 3,352 / 6,448 / 3,844 | 10,996 |
| churn | V6r+V4 R6 | 0.5 | 0/4 | 321 | 3,436 / 5,546 / 3,762 | 9,610 |
| churn | V6r+V4 R6 | 1.0 | 0/4 | 152 | 3,840 / 5,242 / 3,954 | 8,839 |
| split5050 | V6+V4 R5 | 0.0 | 0/4 | 0 | 4,136 / 9,175 / 4,354 | 17,845 |
| split5050 | V6+V4 R5 | 0.5 | 0/4 | 0 | 4,136 / 9,175 / 4,354 | 17,845 |
| split5050 | V6+V4 R5 | 1.0 | 0/4 | 0 | 4,136 / 9,175 / 4,354 | 17,845 |
| split5050 | V6r+V4 R6 | 0.0 | 0/4 | 0 | 3,352 / 14,698 / 3,609 | 11,347 |
| split5050 | V6r+V4 R6 | 0.5 | 0/4 | 0 | 3,352 / 14,698 / 3,609 | 11,347 |
| split5050 | V6r+V4 R6 | 1.0 | 0/4 | 0 | 3,352 / 14,698 / 3,609 | 11,347 |

**Not tested: the split.** The split scenario builds a different simulator
class (SplitTri) that this script does not patch, so its three FRAC rows are
identical and show today's rule only.

Notes (17 Dec 2026):
- The simulator does not reproduce V6r+V4's lopsided load on the code at
  100 nodes (here 29-30%; on the code 60-94%), so whether the floor fixes the
  code's pile-up needs a run on the code.
- No data was lost in any run, with or without the floor.
