# 2C.6e · What should a water cell represent?

Use continuous biomass densities for the first integrated Phase 2D reference.
Keep discrete demographic territories independent of the water mesh for
experiments involving extinction and recruitment. A cell-sized bud bank
changes the biology whenever the numerical grid changes.

![Drought recovery and wet strip comparison](representation.png)

Lines show landscape means. Shading spans the 12 stochastic replicates.
The right panel has overlapping lines where treatments give similar totals.
It shows the end of the dry period, before rewatering.

## What changed under uniform drought?

Mean shoot biomass after 180 days of recovery in g/m². The last column counts
cell-bound landscapes with any surviving shoots of the initially rare population.

| Water cell width | Continuous | Cell-bound | Fixed 50 cm territory | Rare recovery, cell-bound |
|---|---:|---:|---:|---:|
| 12.5 cm | 270.38 | 0.27 | 215.60 | 0/12 |
| 25 cm | 270.38 | 86.94 | 215.60 | 0/12 |
| 50 cm | 270.38 | 215.60 | 215.60 | 3/12 |
| 100 cm | 270.38 | 269.18 | 215.60 | 9/12 |

At 5% shoot share and full support the rare target is 0.25 g of bud tissue
per m². A 20 mg bud requires 0.08 m², or a square about 28.3 cm wide. This
is a construction threshold under the assumed allocation, not a minimum
viable species range. No completed rare buds remained after establishment
in the two finest cell-bound treatments.

Fixed territories recovered rare shoots in the same three replicates on
every grid. Identical water and random streams make this a consistency
check by construction. The 50 cm territory is illustrative. We have no
evidence that it is the correct physical area for any particular species.
Continuous tissue can retain tiny viable fractions and therefore overstate
recovery. Its invariance alone cannot establish realistic survival.

## What if water is uneven?

During drought a 25 cm strip along the left boundary receives 8 mm per
layer daily. Each grid receives 4 litres per layer over the 4 m² landscape.
A 50 cm grid averages the strip to 4 mm over twice the area. A 1 m grid
averages it to 2 mm over four times the area. Evaporation and uptake respond
nonlinearly. Continuous mean shoots at the end of drought were 36.70, 36.70,
73.39 and effectively zero g/m² in ascending cell width order.

Pooling within fixed 50 cm territories already broadens the strip on fine
grids. Those runs retained about 73.40 g/m² for the three finer grids and
effectively zero on the coarsest. Separate scales protect the demographic
unit but cannot recover spatial information lost by averaging. For Phase 2D,
resolve the feature of interest and debit water at its source before pooling
plant uptake. Preserve a fine-grid reference for narrow refuges.

## Protocol and limits

[All 500 census records](representation.csv) cover a 2 × 2 m landscape.
Start two identical fast populations at 5% and 95% with combined densities
of 150 g/m² shoots, 50 reserves and 5 bud tissue. These are independent
populations as in the [identity experiment](PopulationIdentity.md).
Use the [all-tissue upkeep rule](BudResolution.md), 150 g/m² support and
20 mg each for bud mass and activation cost. Each representation gets
720 wet days at 8 mm per layer daily. Fork into complete drought and wet
strip treatments for 1,800 days and then restore full water for 180 days.
There is no lateral spread, off-territory root access, water carryover or
terrain routing. The two populations share canopy and local water.

- Continuous uses deterministic fractional bud tissue, proportional upkeep,
  mortality and activation, and a numerical shoot cutoff of 10⁻¹² g/m².
  It runs once per width. It is a distinct control with different extinction
  behaviour from whole buds and the 10 mg shoot minimum.
- Cell-bound uses a discrete bank per population per environmental square.
- Territory uses fixed 50 cm squares with water mapped by aligned area
  overlap. Discrete models share the same patch code and use 12 disconnected
  replicate landscapes per width. Replicates use successive random draws
  within each population. Streams restart per treatment. Different site counts
  do not pair individual mortality events across resolutions.

Census densities are g/m², including ready bud mass. Active fractions report
area with shoots. Peak absolute cumulative plant mass residual per population
and site was below 5.1 × 10⁻¹¹ g. Daily water residual was below 2.6 × 10⁻¹⁵ L
per site. This is a synthetic stress test of representation, not field validation.

## Reproduce

```sh
python3 -m landscape.spatial_representation
python3 -m landscape.representation_plot
python3 -m unittest discover -s tests
```
