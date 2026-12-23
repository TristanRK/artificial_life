# Version 0.2 · Travel-range sensitivity

Longer daily vision and travel delay some extinctions and allow more births. They do not keep a herd alive for two years, restore juvenile condition, or produce a maturation. The 16 m default stays in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated with vision and travel both set to 16, 32, 48 or 64 m. Starvation remained 14 days. Reproduction was compared on and off. Growth cost, intake, tissue reserves and the 0.05 MJ travel buffer were unchanged. The 16 m rows reproduce the published multiyear census.

| Width | Range | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 16 m | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 32 m | 6 | 54 | 0 | 0 | 0 | 249.4 |
| 96 m | 48 m | 12 | 60 | 0 | 0 | 0 | 246.5 |
| 96 m | 64 m | 12 | 60 | 0 | 1 | 0 | 293.7 |
| 192 m | 16 m | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 32 m | 63 | 111 | 0 | 3 | 0 | 419.4 |
| 192 m | 48 m | 68 | 116 | 0 | 4 | 0 | 454.9 |
| 192 m | 64 m | 68 | 116 | 0 | 9 | 0 | 625.2 |

Each row pools 12 runs with mortality and reproduction enabled. With reproduction off, every range still ends with 48 deaths and 0 survivors on both landscapes. Across all 192 runs, year-2 survivors, maturations and second-generation births remain 0. The latest extinction is day 764, still inside the two-year window that ends on day 790.

A follow-up of the reproduction runs counted 53 juveniles at 16 m and 80 at 64 m. Median juvenile growth rose from 20.1 kg to 25.1 kg, and the largest juvenile reached 128.9 kg at 64 m against 89.0 kg at 16 m. Ten juveniles lived at least 347 days at 64 m, against two at 16 m. None of the 80 reached the 148 kg needed to mature, and none regained 90% tissue after the floor.

The [juvenile diagnosis](JuvenileFailure.md) found maintenance meals a median 58 m from collapsing 16 m grazers. Extending the daily step to 64 m covers that median distance, yet the herds still collapse. The [forage recovery diagnosis](ForageRecovery.md) finds that the longer step lets grazers consume those meals, after which the landscape no longer holds a maintenance ration. Longer local movement is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. The [one-founder travel check](LoneTravel.md) later found the same depletion with a single grazer at 64 m. The 16 m step remains a patch-scale feeding decision, not a calibrated daily travel distance. Field calibration, the maturation cost and the starvation threshold stay experimental.

Regenerate the [run summaries](travel_range_trials.csv) with `python3 -m landscape.travel_range_trials`.
