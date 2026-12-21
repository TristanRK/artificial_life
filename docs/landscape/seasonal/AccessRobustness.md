# Phase 2C.5i · Does the lower soil layer improve the regrowth rule?

**The 1.6 mm topsoil check closely reproduced the two-layer results
with a 2 mm request and 80% requirement.** Both retained seven occupied
cells after 20 standard years. None shared a cell with the deep group.
Keep the lab defaults unchanged while investigating the surviving patches.

![Water requirements, year-ten production and 20-year persistence](access_robustness.png)

## Design

The [previous experiment](RegrowthRules.md) compared a weighted water
threshold with an immediate test of available water. Here we vary the
request and required fraction independently, then compare the two-layer
test against topsoil alone. All cases retain deep uptake, canopy feedback,
the initial 65 g/m² per group and no new seeds. Only the shallow group's
moisture permission changes. Each case uses weather seeds 0–2 crossed
with uniform-within-texture and moderately patchy soil (pattern 0).

The 12 × 12 valley has three soil strips. Each annual comparison pools
six valleys, or 864 cells. They share weather and terrain. These are
matched scenarios with six landscape outcomes per case. The cells
cannot be counted as independent replicates.

### What each decision tests

U and L are available upper and lower water after evaporation and uptake.
With test request Q and fraction F, permission requires

    min(U, 0.85 Q) + min(L, 0.15 Q) ≥ F Q

The test withdraws no water. The default rule remains 0.85 U + 0.15 L
above 2 mm. The two-layer reference uses Q = 2 mm and F = 80%. Thus
the lower layer contributes at most 0.3 mm. As lower water ranges from
zero to 0.3 mm the minimum upper water falls from 1.6 to 1.3 mm.
Above that lower storage, the reference is equivalent to requiring
1.3 mm of upper water. We use those two endpoints as topsoil controls.
They bound permission on identical states. Feedback can make their
long-term outcomes diverge in either direction.

The factorial sweep crosses 1, 2 and 4 mm with 60%, 80% and 95%.
At 95%, the upper layer alone cannot satisfy the request, even if
saturated. A minimum of 10% of the test request must come from the
lower layer. That is a structural change from 60% and 80%.

### Time horizons

- Standard rainfall (500 mm, 180 wet days) runs the nine combinations
  for ten years. The two-layer reference continues to year 20 alongside
  the current rule and both topsoil controls.
- Wetter (750 mm, 180 wet days) and longer (500 mm, 300 wet days)
  compare those same four main rules over ten years.
- Every climate has 35 one-hour storms annually. The complete design
  totals 120 histories and 1,440 simulated years.

### Reading the data

[Valley histories](access_robustness.csv) and [pooled results](access_summary.csv)
include year-end living shallow mass, peak daily shoots per cell and
annual biomass production. Values are means in g/m² across all cells.
Production is gross growth before maintenance and losses. Internal
reserve transfers are separate. Occupied means living shallow mass
above 0.01 g/m². Active means peak shoots reached 0.01 g/m² during
the year. Substantial counts cells above 1 g/m² living mass at year end.
That additional threshold is a sensitivity check, not a viability test.

For each day of the two-layer reference, diff counts cells where the
topsoil control would decide differently given the same water stores.
Ready counts that subset with shallow shoots below 15 g/m², positive
reserves and positive buds immediately before regrowth. These are cell-days.
The separate topsoil simulations allow plant and water histories to diverge.
Higher and lower count matched valley outcomes relative to the two-layer
reference with a tolerance of 10⁻¹⁰. Max absolute delta is the largest
paired difference in magnitude.

## Reproduction

From the repository root run

```sh
make -C landscape
python3 -m landscape.access_robustness
python3 -m landscape.robust_access_report
python3 -m landscape.robust_access_plot
python3 -m unittest discover -s tests
```

## Results

The default and two-layer branches reproduced all 360 archived annual
valley comparisons for occupancy, shared area and deep occupancy through
year ten. The first five years also matched living mass and reserves.
Annual living biomass, reserve and water checks passed. Maximum absolute
year-end water residual was below 6 × 10⁻¹⁰ mm.

### Does request size matter?

Year-ten shallow occupancy out of 864 under standard rainfall follows.

| Request | 60% | 80% | 95% |
|---|---:|---:|---:|
| 1 mm | 77 | 74 | 2 |
| 2 mm | 76 | 77 | 2 |
| 4 mm | 50 | 45 | 2 |

At 60–80%, the two smaller requests supported similar year-ten occupancy
and gross production (9.77–10.26 g/m²). At 95%, production fell to
0.23–0.25 g/m². Requiring both layers changes the decision sharply.
This grid cannot locate the precise transition or establish an optimal
physiological requirement. The 4 mm, 80% case led at year five with
296 cells, yet only 45 remained five years later.

### How much does the lower layer change?

| Climate and census | Current | Two layers | Upper ≥ 1.3 mm | Upper ≥ 1.6 mm |
|---|---:|---:|---:|---:|
| Standard year 10 | 31 | 77 | 78 | 79 |
| Wetter year 10 | 0 | 8 | 7 | 8 |
| Longer year 10 | 0 | 0 | 0 | 0 |
| Standard year 20 | 0 | 7 | 8 | 7 |

Over 6,307,200 standard reference cell-days the 1.3 mm and 1.6 mm
controls disagreed with reference permission on 7,287 and 22,971
cell-days respectively. Only 1,431 and 2,841 of those differences
occurred when shallow plants had shoots below 15 g/m², buds and reserves.
Even a rare difference can alter later water use. The maximum annual
occupancy difference within a single paired valley was 26 cells for
1.3 mm and six for 1.6 mm. Similar totals cannot establish identical
cell histories. These results favour 1.6 mm as a useful simple comparator.

### What persisted?

At year ten the standard two-layer case retained 66 cells above 1 g/m²
versus zero under the current rule. Mean annual production was 9.77
versus 0.12 g/m². By year 20 the reference retained seven cells above
1 g/m² and seven with active shoots. Mean production was 1.67 g/m²
versus 1.66 for the 1.6 mm control. All seven reference survivors were
in patchy soil, one under weather seed 0 and six under seed 2. The
three uniform-within-texture runs had none.

The reference had 68 shared cells at year ten, two at year fifteen
and zero by year nineteen. Both groups still occupied the two surviving
valleys in year twenty. That supports landscape-scale persistence over
the observation period without demonstrating stable local coexistence.
The experiment records counts, so it cannot establish the exact locations
or continuous occupancy of the final seven cells.

**Next test** — Track individual cells, vary soil pattern seeds and
compare the two-layer reference with the 1.6 mm control. Check whether
the final cells occupy repeatable hydrological refuges and retain biomass
when the weather sequence changes. The restricted soil sample and
synthetic thresholds do not justify choosing a permanent species rule.
