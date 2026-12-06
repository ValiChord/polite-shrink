# Leave gently

N = 200, R = 5, 3000 ticks, seeds from 920000. gentle: a node that may shrink announces with probability (c - R)/c; gentle-ann: c excludes announced leavers. Baselines from fly_vs_v7.jsonl (same seeds). 'cancels' = announced shrinks abandoned at re-check (racing wasted).

| scenario | rule | runs losing data | 95% CI | stored before storm | stored at end | time below R | re-fetch | announces | cancels |
|---|---|---|---|---|---|---|---|---|---|
| activation | V6+alongside | 0/24 | 0-14% | 4,352 | 3,839 | 0 | 14,564 | 2,372 | 198 |
| activation | V6+alongside gentle | 0/24 | 0-14% | 4,090 | 3,516 | 0 | 12,847 | 2,253 | 156 |
| activation | V6+alongside gentle-ann | 0/24 | 0-14% | 3,214 | 3,050 | 0 | 3,706 | 1,686 | 48 |
| activation | V7 | 0/24 | 0-14% | 2,885 | 2,885 | 0 | 173 | 1,303 | 58 |
| activation | V7 gentle | 0/24 | 0-14% | 2,883 | 2,883 | 0 | 85 | 1,263 | 44 |
| activation | V7 gentle-ann | 0/24 | 0-14% | 2,840 | 2,840 | 0 | 5 | 1,215 | 22 |
|  |  |  |  |  |  |  |  |  |  |
| storm | V6+alongside | 0/24 | 0-14% | 4,352 | 3,656 | 13 | 13,803 | 2,278 | 165 |
| storm | V6+alongside gentle | 0/24 | 0-14% | 4,090 | 3,371 | 17 | 12,731 | 2,232 | 137 |
| storm | V6+alongside gentle-ann | 1/24 | 0-21% | 3,214 | 3,048 | 23 | 7,703 | 1,943 | 67 |
| storm | V7 | 2/24 | 1-27% | 2,885 | 2,883 | 61 | 1,171 | 1,346 | 63 |
| storm | V7 gentle | 1/24 | 0-21% | 2,883 | 2,871 | 60 | 1,080 | 1,306 | 47 |
| storm | V7 gentle-ann | 2/24 | 1-27% | 2,840 | 2,851 | 65 | 997 | 1,253 | 24 |
|  |  |  |  |  |  |  |  |  |  |
| flashcrowd | V6+alongside | 0/24 | 0-14% | 4,352 | 3,951 | 0 | 15,175 | 2,522 | 215 |
| flashcrowd | V6+alongside gentle | 0/24 | 0-14% | 4,090 | 3,866 | 0 | 13,016 | 2,366 | 172 |
| flashcrowd | V6+alongside gentle-ann | 0/24 | 0-14% | 3,214 | 3,163 | 0 | 3,704 | 1,689 | 48 |
| flashcrowd | V7 | 0/24 | 0-14% | 2,885 | 2,999 | 0 | 173 | 1,307 | 58 |
| flashcrowd | V7 gentle | 0/24 | 0-14% | 2,883 | 2,997 | 0 | 85 | 1,268 | 44 |
| flashcrowd | V7 gentle-ann | 0/24 | 0-14% | 2,840 | 2,954 | 0 | 5 | 1,220 | 22 |
|  |  |  |  |  |  |  |  |  |  |
| churn | V6+alongside | 0/24 | 0-14% | 4,272 | 3,403 | 22 | 16,427 | 2,532 | 202 |
| churn | V6+alongside gentle | 0/24 | 0-14% | 3,928 | 3,183 | 25 | 13,171 | 2,308 | 133 |
| churn | V6+alongside gentle-ann | 0/24 | 0-14% | 3,668 | 3,169 | 25 | 8,902 | 2,051 | 70 |
| churn | V7 | 0/24 | 0-14% | 2,866 | 3,029 | 100 | 2,868 | 1,444 | 78 |
| churn | V7 gentle | 0/24 | 0-14% | 2,895 | 3,002 | 102 | 2,918 | 1,419 | 60 |
| churn | V7 gentle-ann | 0/24 | 0-14% | 2,846 | 2,996 | 100 | 2,721 | 1,366 | 33 |
|  |  |  |  |  |  |  |  |  |  |
| storm30 | V6+alongside | 1/100 | 0-5% | 4,462 | 3,548 | 13 | 14,899 | 2,363 | 182 |
| storm30 | V6+alongside gentle | 0/100 | 0-4% | 4,081 | 3,258 | 16 | 11,609 | 2,206 | 130 |
| storm30 | V6+alongside gentle-ann | 3/100 | 1-9% | 3,319 | 3,040 | 23 | 7,230 | 1,942 | 64 |
| storm30 | V7 | 6/100 | 2-13% | 2,904 | 2,877 | 63 | 1,209 | 1,355 | 66 |
| storm30 | V7 gentle | 3/100 | 1-9% | 2,884 | 2,863 | 63 | 1,085 | 1,310 | 49 |
| storm30 | V7 gentle-ann | 7/100 | 3-14% | 2,844 | 2,843 | 66 | 983 | 1,248 | 22 |
|  |  |  |  |  |  |  |  |  |  |
| storm40 | V6+alongside | 0/100 | 0-4% | 4,462 | 3,344 | 22 | 14,326 | 2,328 | 166 |
| storm40 | V6+alongside gentle | 0/100 | 0-4% | 4,081 | 3,194 | 23 | 11,303 | 2,180 | 123 |
| storm40 | V6+alongside gentle-ann | 7/100 | 3-14% | 3,319 | 3,029 | 31 | 7,758 | 1,941 | 63 |
| storm40 | V7 | 18/100 | 11-27% | 2,904 | 2,878 | 78 | 1,509 | 1,360 | 66 |
| storm40 | V7 gentle | 25/100 | 17-35% | 2,884 | 2,872 | 79 | 1,426 | 1,320 | 49 |
| storm40 | V7 gentle-ann | 22/100 | 14-31% | 2,844 | 2,851 | 81 | 1,289 | 1,256 | 22 |
|  |  |  |  |  |  |  |  |  |  |
