# Phase 2D.5 · Integrated landscape readiness

**Proceed to a controlled grazing prototype on the 12 × 12 reference.**
The paired lab reproduces the earlier trials and conserves plant mass and water.
Keep the other grid sizes exploratory. Resolution changes how quickly cleared
areas refill. These synthetic trials do not validate field productivity,
animal carrying capacity or a physical movement range.

## Recovery and available shoots

![Seasonal recovery across three grids](ecosystem_validation.png)

The [validation census](ecosystem_validation.csv) covers terrain seed zero
with climate seeds 0–2 on each grid. Grow a mixed stand for one year without
movement. Then use seeds and runners in both branches. Leave one intact and
clear the middle third along both axes of the other. Withhold rain from
the cleared landscape in years 2 and 3. Compare wet and dry ends through
year 6. The cleared square spans 4, 8 and 16 cells per side respectively.
The UI's fixed four-cell shortcut matches the comparison only at 12 × 12.

Lines are medians across three weather sequences. Bands show the full range.
Active means more than 0.01 g/m² of conservative shoots. Each percentage
refers to the central square. The last two columns are whole-valley medians
of total shoots in g/m² in the disturbed branch.

| Grid | Active Y4 wet | Active Y6 wet | Y6 wet shoots | Y6 dry shoots |
|---|---:|---:|---:|---:|
| 12 × 12 | 81.25% | 100% | 62.71 | 8.84 |
| 24 × 24 | 39.06% | 96.88% | 65.51 | 10.62 |
| 48 × 48 | 34.38% | 79.69% | 71.13 | 10.69 |

Conservative plants dominated median year-six shoot mass on all grids.
Recovery of local cover and valley-wide biomass give different answers.
Runners and seeds travel fixed numbers of cells, so their reach relative
to the domain declines with refinement. Terrain sampling and water routing
also change. This comparison cannot isolate those effects. The dry-season
drop in shoots is a useful resource constraint for the next experiment.

## Replay and accounting

Nine paired runs saved one day before rain exclusion ended. Compare every
state array, setting, daily history and ledger after restoring, then again
after the last excluded day and 180 days of recovery advanced in different
batch sizes. All matched exactly. All 120 reference-grid strategy censuses
matched [the archived trial](Recolonisation.md) for gap mean shoots, valley
mean shoots and active counts. Maximal absolute residuals were below
3.7 × 10⁻¹² mm cumulative water, 2.8 × 10⁻¹² g/m² cumulative strategy mass
and 1.1 × 10⁻¹⁵ g/m² daily reproduction transfers. Clearance retains litter.

## Interactive performance

[Backend benchmark](ecosystem_benchmark.csv) measured two synchronized
landscapes on one machine with a full 730-day display window. Each batch
produces one frame. Encode that same frame first as JSON, then with packed
float64 layers and history plus a JSON header. Totals add each encoding
time separately to the common simulation and frame preparation time.
Medians use ten samples for short steps and three for years. These are
sequential timings on evolving worlds. They exclude socket compression,
network transfer, rendering and playback delays.

| Grid | 5 days JSON | 5 days packed | Packed year |
|---|---:|---:|---:|
| 12 × 12 | 12.2 ms | 6.4 ms | 300 ms |
| 24 × 24 | 20.3 ms | 8.4 ms | 387 ms |
| 48 × 48 | 54.7 ms | 19.1 ms | 797 ms |

The browser requests the new format and still accepts legacy JSON.
The 48 × 48 one-day median fell from 36.0 to 6.6 ms. Long jumps remain
dominated by stepping. No model parameters, checkpoint formats or scientific
precision changed. Chrome exercised all three grid sizes on a separate port.

## Phase 3 entry conditions

Use the existing 96 m valley convention explicitly for the first grazing
scenario, with 8 m cells on the reference grid. Before moving animals,
verify an isolated bite against available live shoots. Multiply density
by 64 m² to obtain grams per cell. Debit exactly once, record ingestion,
assimilation and waste with declared energy units, and keep reserves and
dormant tissue inaccessible. Verify zero-grazer replay, oversubscribed cells
and checkpoint resumption before interpreting ungrazed versus grazed branches.
Moving agents should use distances in metres. Revisit mesh-dependent dispersal
before interpreting comparative runs across resolutions.

## Reproduce from the repository root

Run the benchmark separately from CPU-intensive tests.

```sh
python3 -m lab.ecosystem_benchmark
python3 -m lab.ecosystem_validation
python3 -m lab.ecosystem_report
python3 -m unittest discover -s tests
(cd lab && npm run build)
node lab/ecosystem-test.cjs
```

The last command needs the updated local server, Chrome and Playwright.
Set LAB_URL for a different port. The browser check creates a local test save.
