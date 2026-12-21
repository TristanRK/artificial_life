# Phase 2C.5 · Can plants return after clearance?

Open [Soil & plants](http://127.0.0.1:8740/#valley), select **Gap recovery**
and leave the soil on moderate patches. Advance to **Year end**, then
**+1 day**. The outlined square should be empty in both maps. Run the
decade and compare the gap counts at each year end. Select **Live shoots**
to see how much vegetation is above ground. The group map also counts
reserves and buds.

## Design

The [paired valley](H04b10.md) uses 8 m cells. All treatments start
with a common year of growth. At dawn on day 1 of year two we transfer
the shoots, reserves and buds of both groups in the central 32 × 32 m
square to litter. We leave soil and water intact. No seeds survive from
an earlier season. A return requires immigration.

The [experiment](recovery.csv) crosses three weather sequences and
three moderate soil patterns. Each combination runs for ten years with
three treatments. The first two are visible in the lab.

- **Moving seeds** split equally between four neighbours. Shares directed
  out of the valley remain at the source. Seeds move at most 8 m per year.
- **Local seeds** stay in the parent cell. This control uses the same
  reproductive rules and isolates the effect of transport.
- **No seeds** skips reproduction to retain the original plant dynamics
  outside the clearing.

## Experimental assumptions

At dawn on day 120 of years 2–10 each group allocates 5% of shoots above
15 g/m² to seeds. Both groups disperse before either recruits. Per cell,
the combined establishment limit is 2 g/m² times the fraction of the
400 g/m² shoot capacity still open times upper-layer water availability
(linear from zero to 10 mm, then saturated). Groups share this limit
in proportion to arrivals. Group allocations below 0.02 g/m² fail.
Successful mass becomes shoots (60%), reserves (30%) and buds (10%).
Failed mass becomes litter at the destination. The existing daily water
competition and plant budgets then run as usual.

These synthetic assumptions describe a pulse of propagule biomass.
There is no persistent seed bank, individual germination probability
or long-distance transport. The timing and rates have no field calibration.
Each pulse checks conservation across the valley for each group.

## Measurements

Rows report conditions after days 1, 120 and 365 in years 2–10. Occupied
cells exceed 0.01 g/m² combined living mass. Group counts use the same
threshold separately. Shared cells exceed it for both. Living and valley
are mean living mass in g/m² within the gap and across the whole valley.
The residual is cumulative water imbalance in mm. Annual reseeding can
maintain occupancy without a self-sustaining population.

Reproduce with `make -C landscape`, then `python3 -m landscape.recovery`.

## Results across nine weather and soil combinations

Neither control had any occupied gap cells at any recorded point.
That follows directly from the clearance and lack of immigration.
With movement, the gap filled in stages. Counts below are medians
with ranges across scenarios. Mass is the median across gap means.

| Year end | Occupied out of 16 | Shallow group | Deep group | Living g/m² |
|---|---:|---:|---:|---:|
| 2 | 10 (10–12) | 0 | 10 (10–12) | 9.72 |
| 3 | 16 (10–16) | 0 | 16 (10–16) | 35.75 |
| 4 | 16 | 3 (0–4) | 16 | 46.65 |
| 10 | 16 | 0 | 16 | 51.15 |

On day 120 of year three, shallow plants occupied 5–10 cells in
every run. By year end none remained above threshold. The deep group
occupied every cell at every year end from year four onward. The
largest absolute water residual across all 729 observations was below
4 × 10⁻¹⁰ mm.

This is evidence for spatial recovery under the chosen assumptions.
It leaves open whether recruitment timing, the initial split between
shoots and reserves, or later resource competition limits shallow
persistence. Next, stop immigration after recovery and follow recruits
through the dry season before changing the biological rules.

[Phase 2C.5b](Recruitment.md) follows recovery after blocking immigration
and distinguishes new recruitment from remaining tissue below threshold.
