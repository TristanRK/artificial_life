# Phase 3D.4 · Landscape size and grazing density

On wet-season entry day 60, four grazers with the higher intake ceiling went from a mean longest maintenance shortfall of 77.2 consecutive days on the 96 m landscape to zero on the 192 m landscape. At the same grazing density, with 16 grazers on the larger landscape, the mean was 75.6 days. The strongest improvement came when the area per grazer increased. For late dry-season entry on day 300, no grazer refilled both energy stores under any tested combination.

| Square width | Grazers | Day 60 longest shortfall | Day 60 fully recovered | Day 300 longest shortfall |
|---:|---:|---:|---:|---:|
| 96 m | 1 | 0.0 days | 12 / 12 | 155.5 days |
| 192 m | 1 | 0.0 days | 12 / 12 | 148.8 days |
| 96 m | 4 | 77.2 days | 1 / 48 | 156.9 days |
| 192 m | 4 | 0.0 days | 47 / 48 | 152.8 days |
| 192 m | 16 | 75.6 days | 20 / 192 | 156.0 days |

The table uses the 20% higher intake ceiling. At baseline intake, four early entrants averaged 80.6 days on the smaller landscape and 2.4 days on the larger one. At the original density, 16 early entrants on the larger landscape averaged 79.2 days. Similar shortfall durations at equal density can still accompany different chances of fully recovering.

## Design and limits

The 240 runs use two entry dates, six weather seeds, two placement and decision seeds, two intake ceilings, and five width and count combinations. Each run lasts 160 days and starts with the same individual depletion history. The 12 × 12 and 24 × 24 grids use 8 m cells, a 16 m daily travel cap, and directed movement. Compare one with four and four with sixteen across widths for the two fixed-density comparisons. The one- and four-grazer groups also allow fixed-count comparisons.

The terrain generator uses the same valley profile over each grid. Doubling width lowers slopes and changes how topography and soil patches are sampled at the cell scale. These comparisons therefore measure a larger model landscape with the same generator rather than the isolated effect of moving a boundary. The windows and severe depletion at entry also affect the number of consecutive shortfall days observed. Grazers persist at the tissue floor, so these durations represent energy shortages and cannot calibrate time to death.

The [individual results](recovery_landscape_size.csv) reproduce the earlier 96 m records for every matching scenario. Regenerate with `python3 -m landscape.recovery_landscape_size`.
