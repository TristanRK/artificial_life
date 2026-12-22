# 2D.1 · Continuous vegetation on the seasonal catchment

The headless exchange works. Seasonal persistence remains unresolved. Keep H04
as the interactive reference and use the new model for controlled experiments.

## Paired drought

![Rain exclusion and timing trials](integrated.png)

The left panel shows medians and ranges of the annual maximum of daily
landscape mean shoots. The right connects matched year-two branches. The
vertical scale is logarithmic above 0.0001 g/m² and linear below it to retain
zeros. These synthetic experiments do not predict field productivity.

[Six weather sequences](integrated_trials.csv) use the same 12 × 12 mixed
soil valley, terrain seed zero and climate seeds 0–5. Start the entire map
at 150 g/m² shoots, 50 reserves and 5 dormant tissue. After a common year
branch each world. Withhold all rain for years 2 and 3 on one branch and
resume the original schedule through year 6. The other receives 500 mm
annually in 35 storms over the first 180 days. No immigration or dispersal.

| Year | Control median peak (g/m²) | Exclusion median peak (g/m²) |
|---|---:|---:|
| 1 | 175.2 | 175.2 |
| 2 | 8.127 | 0.0152 |
| 3 | 6.896 | 3.37 × 10⁻¹⁰ |
| 4 | 6.438 | 0.318 |
| 5 | 6.435 | 0.0148 |
| 6 | 5.653 | 0.00051 |

The initial stand was prescribed. Year one includes those starting shoots.
Controls already lose much of their initial biomass by the first dry season.
Three excluded branches had no shoots throughout years 4–6. Tiny values in
other branches can reflect fractional tissue and should not be interpreted
as viable individuals. Annual peak means can hide local refuges.

## Rain timing check

[Year-two diagnostics](integrated_diagnostic.csv) branch from the same six
end-of-year states with unchanged temperature and atmospheric demand.

| Supply | Median peak shoots (g/m²) | Median uptake (mm) | Median evaporation (mm) |
|---|---:|---:|---:|
| 35 storms, 500 mm | 8.13 | 6.73 | 347.59 |
| Equal daily doses for 180 days, 500 mm | 0.0152 | 0.00139 | 500.00 |
| 8 mm daily all year, 2,920 mm | 248.20 | 508.54 | 586.46 |

Small daily doses can be consumed by surface evaporation before plants
access the upper layer. Sparse shoots also request very little water.
Seasonal controls ended year two with median reserves of 37.27 g/m² but
only 0.000016 g/m² of dormant tissue. Activation requires both. Timing
matters, but these runs cannot separate evaporation priority, bud depletion
and canopy-limited demand. The abundant branch changes both timing and total.
Use the timing cases as regression controls for the next strategy comparison.

## Exchange contract

Select `landscape.integrated.Integrated` for the single fast density strategy,
`Integrated(planted=False)` for the legacy bare control, or the existing
`Catchment` with H04 pools for the legacy vegetation update. Bare H04 retains
its prescribed background extraction. An empty cell in the density model
has evaporation and no plant uptake. The lab and its checkpoint format are unchanged.

1. Use the catchment's dated weather, surface entry, recharge, drainage and
   routing. Entry feedback uses the pre-update canopy.
2. For daily demand D and cover C, request 0.8 DC. Evaporation takes up to
   D minus the request from upper water. Allocate up to 85% of the request
   from remaining upper water and 15% from lower water. Debit each source
   once. Water in mm equals litres per m². No lateral root access.
3. Apply the [continuous control](SpatialRepresentation.md) to actual uptake.
   Old dormant tissue pays upkeep before construction. Activation moves equal
   masses of reserves and dormant tissue to shoots. Litter remains in the
   mass budget. History records pool means and fluxes in g/m². Regrowth
   reports both contributions. Mortality denotes transfer to litter.
4. Preserve the catchment's daily water check and verify each cell's biomass
   change against growth minus respiration. Across the paired experiment,
   maximum absolute annual mean mass residual was below 9 × 10⁻¹³ g/m²,
   cumulative water residual below 3 × 10⁻¹² mm.

The versioned headless checkpoint saves maps, pools, weather settings, imported
weather, day, exclusion deadline, ledger and history. Weather draws depend
on seed and model year. The density update is deterministic. Reapply any
external step options or future manual pulses when resuming. H04-specific
plant overrides and subdaily plant updates are unavailable for this strategy.

## Run from the repository root

Build the native routing library with `make -C landscape` if needed.

```python
from landscape.integrated import Integrated

world = Integrated(n=12, seed=0)
world.configure(dict(weather='seasonal', climate_seed=0))
world.run(365).save('year-one.npz')
control = world.branch()
drought = Integrated.load('year-one.npz')
drought.dry_until = drought.day + 730
for branch in (control, drought):
    branch.run(1095)
    print(branch.day, branch.history[-1]['shoots'], branch.residual())
```

```sh
python3 -m landscape.integrated_trials
python3 -m landscape.integrated_plot
python3 -m unittest discover -s tests
```
