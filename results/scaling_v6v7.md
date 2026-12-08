# Scaling of V6+V4 and V7+V4 with N (20 seeds per row; R = 5; ring 512; clamp 2; 40% killed at t = 2500; run to t = 5000)

| N | rule | startup settle (median ticks) | back at R after storm (median) | resettle after storm (median) | never back | any loss | stored before storm | busiest 10% | resizes/agent |
|---|---|---|---|---|---|---|---|---|---|
| 12 | V6+V4 | 1018 (16/20 settled) | 52 | 133 (20/20) | 0 | 0 | 3,017 | 32% | 9.7 |
| 25 | V6+V4 | 1589 (7/20 settled) | 46 | 157 (20/20) | 0 | 0 | 3,453 | 44% | 17.9 |
| 50 | V6+V4 | 1602 (10/20 settled) | 50 | 264 (20/20) | 0 | 0 | 3,634 | 64% | 18.4 |
| 100 | V6+V4 | 1417 (15/20 settled) | 56 | 242 (20/20) | 0 | 2 | 3,828 | 85% | 18.1 |
| 200 | V6+V4 | 1271 (17/20 settled) | 54 | 188 (20/20) | 0 | 0 | 3,851 | 92% | 16.4 |
| 400 | V6+V4 | 1236 (20/20 settled) | 56 | 262 (20/20) | 0 | 0 | 4,377 | 91% | 15.8 |
| 12 | V7+V4 | 239 (20/20 settled) | 107 | 0 (20/20) | 0 | 0 | 2,768 | 27% | 1.9 |
| 25 | V7+V4 | 368 (20/20 settled) | 109 | 0 (20/20) | 0 | 0 | 2,765 | 29% | 3.2 |
| 50 | V7+V4 | 482 (20/20 settled) | 133 | 0 (20/20) | 0 | 2 | 2,826 | 26% | 4.4 |
| 100 | V7+V4 | 605 (20/20 settled) | 164 | 0 (20/20) | 0 | 1 | 2,900 | 33% | 5.7 |
| 200 | V7+V4 | 770 (20/20 settled) | 182 | 0 (20/20) | 0 | 2 | 2,935 | 38% | 6.8 |
| 400 | V7+V4 | 853 (20/20 settled) | 260 | 0 (20/20) | 0 | 3 | 3,083 | 50% | 8.0 |

Fits of the medians against N (y = a + b ln N, and y = c N^p):

- V6+V4 startup: log fit b = -0.5 ticks per e-fold (R^2 0.00); power fit p = 0.01 (R^2 0.00)
- V6+V4 back: log fit b = 1.8 ticks per e-fold (R^2 0.39); power fit p = 0.04 (R^2 0.38)
- V6+V4 resettle: log fit b = 29.2 ticks per e-fold (R^2 0.46); power fit p = 0.16 (R^2 0.51)
- V7+V4 startup: log fit b = 179.7 ticks per e-fold (R^2 1.00); power fit p = 0.36 (R^2 0.97)
- V7+V4 back: log fit b = 41.6 ticks per e-fold (R^2 0.88); power fit p = 0.25 (R^2 0.94)
