# C2 independent review of 850cf82

Accept the discovery measurements. Keep pooling experimental. This review supersedes the [handoff](MilestoneC2Handoff.md).

## How much pooling did survival require under this policy?

I replayed all pooled runs and matched each dawn's stock, request, intake and unmet energy within 1e-7 in the recorded units. I counted positive bites via the length of the cell list returned by pool_request. I then reran only the pooled arm with cell_order(stock) restricted to its first three entries, keeping free global access and the same settlement. The table shows placement 0 for cell counts. Both placements agreed on outcomes. Global deterministic pooling ignores starting position, so there are six distinct weather histories.

| Weather | Peak cells per day | Days above three | Unlimited outcome | Three-cell extinction day |
| --- | ---: | ---: | --- | ---: |
| 0 | 131 | 134 | Alive at 790 | 741 |
| 1 | 133 | 188 | Alive at 790 | 389 |
| 2 | 115 | 155 | Alive at 790 | 745 |
| 3 | 61 | 67 | Died 355 | 343 |
| 4 | 70 | 71 | Died 356 | 341 |
| 5 | 64 | 73 | Died 357 | 340 |

At 8 m between adjacent centres, a 16 m path permits the origin plus at most two new centres. Even choosing three cells anywhere failed under richest-first depletion. Different choices can preserve future stock differently. This experiment gives no proof that every local policy fails. A local route remains useful as a controlled comparison.

## Corrections for the next report

- The [C2 report](MilestoneC2.md) groups weather 1 with late shortages. Richest-first first misses at dawn 362 there, proportional at 715. Unlimited survival includes episodes of unpaid maintenance. Track condition through recovery.
- In landscape/c2_access.py, run_arm exports spent_mj as maintenance_mj. Required maintenance equals paid plus unmet. Also mobile_no_full_cell includes zero-energy days. Preserve that all-dawn comparator under an accurate name.
- Free-grid feeding randomly breaks ties among cells satisfying the request. Pooling always selects the richest first. Match the ranking across caps to isolate pooling. The existing decide function checks any pooled survivor and skips the seasonal branch even when both policies fail. Report paired rescues and withdrawal failures independently.
- The focused unittest suite passed 35 tests across C1, C2, scenario, forage access, two bouts and multiyear. The independent rerun covered pooling and the three-cell sensitivity. Other arms were reviewed from code and tables.
