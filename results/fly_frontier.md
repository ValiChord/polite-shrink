# Safety per unit of storage, and holder groups

60 seeds (from 920000), N = 200, storm40 world. Layout taken at t = 1499; each hit with 2000 random die-offs per size. 'risk' = measured chance a die-off of that size loses data; 'pred' = copysets prediction from the holder groups alone. 'groups' = minimal holder sets (no superset of another); 'thinnest groups' = groups at the minimum copy count. Re-fetch before = sync up to t = 1499; after = sync from the storm on.

| rule | R | stored | copies | groups | thinnest groups | risk 30% | risk 40% | pred 40% | risk 50% | re-fetch before | re-fetch after | storm40 runs lost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **V6** | 5 | 13,395 | 26.2 | 3 | 1.2 | 0.1% | 0.3% | 0.3% | 0.9% | 3,997 | 2,475 | 0/60 |
| **V6+alongside** | 4 | 3,607 | 7.0 | 4 | 2.1 | 0.9% | 2.6% | 5.0% | 6.2% | 5,918 | 4,152 | 1/60 |
| **V6+alongside** | 5 | 4,357 | 8.5 | 3 | 1.3 | 0.2% | 0.9% | 1.1% | 2.9% | 7,800 | 6,856 | 0/60 |
| **V6+alongside** | 6 | 5,050 | 9.9 | 6 | 2.4 | 0.1% | 0.4% | 0.9% | 1.6% | 9,614 | 9,488 | 0/60 |
| **Fly** | 5 | 4,231 | 8.3 | 27 | 6.1 | 1.4% | 5.7% | 10.0% | 14.5% | 2,387 | 2,995 | 1/60 |
| **Fly** | 6 | 5,300 | 10.4 | 21 | 5.3 | 0.3% | 1.9% | 3.1% | 6.5% | 3,311 | 3,321 | 1/60 |
| **Fly** | 7 | 5,854 | 11.4 | 16 | 3.8 | 0.1% | 0.5% | 0.8% | 2.3% | 4,013 | 3,645 | 0/60 |
| **V7** | 5 | 2,899 | 5.7 | 44 | 31.9 | 6.1% | 23.5% | 29.4% | 55.3% | 183 | 1,302 | 10/60 |
| **V7** | 6 | 3,438 | 6.7 | 41 | 27.6 | 1.6% | 8.7% | 11.2% | 28.6% | 334 | 1,565 | 5/60 |
| **V7** | 7 | 3,950 | 7.7 | 39 | 25.2 | 0.4% | 3.2% | 4.1% | 14.2% | 477 | 1,796 | 1/60 |
| **V7** | 8 | 4,482 | 8.8 | 36 | 22.9 | 0.1% | 1.1% | 1.4% | 6.7% | 567 | 2,018 | 1/60 |
| **Fly+V7 growth** | 5 | 3,115 | 6.1 | 50 | 16.7 | 4.6% | 19.3% | 23.8% | 48.9% | 78 | 1,288 | 12/60 |
| **Fly+V7 growth** | 6 | 3,596 | 7.0 | 46 | 16.6 | 1.3% | 7.7% | 9.4% | 27.4% | 90 | 1,456 | 6/60 |
| **Fly+V7 growth** | 7 | 4,082 | 8.0 | 43 | 16.4 | 0.3% | 3.0% | 3.5% | 14.1% | 104 | 1,705 | 1/60 |
