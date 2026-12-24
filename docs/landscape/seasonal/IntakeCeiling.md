# Version 0.2 · Intake-ceiling sensitivity

A higher intake ceiling increases some births and can delay or hasten extinction. It does not keep a herd alive for two years, produce a maturation, or produce a second-generation birth. The 2.8% default stays in place.

The [two-year lifecycle sweep](Multiyear.md) was repeated with the adult intake ceiling at the baseline 2.8% of body mass, then raised by 10% and 20%. Those ceilings are 5.18, 5.70 and 6.22 kg/day, matching the earlier [seasonal recovery](SeasonalRecovery.md) comparison. Vision and travel stayed at 16 m. Starvation stayed at 14 days. Reproduction was compared on and off. Growth cost, tissue reserves and the travel buffer were unchanged. The baseline rows reproduce the published multiyear census.

| Width | Ceiling | Births | Deaths | Maturations | Survivors after year 1 | Survivors after year 2 | Mean extinction day |
|---|---:|---:|---:|---:|---:|---:|---:|
| 96 m | 5.18 kg | 7 | 55 | 0 | 0 | 0 | 246.4 |
| 96 m | 5.70 kg | 13 | 61 | 0 | 1 | 0 | 275.8 |
| 96 m | 6.22 kg | 8 | 56 | 0 | 0 | 0 | 214.2 |
| 192 m | 5.18 kg | 46 | 94 | 0 | 2 | 0 | 395.7 |
| 192 m | 5.70 kg | 51 | 99 | 0 | 0 | 0 | 327.2 |
| 192 m | 6.22 kg | 50 | 98 | 0 | 2 | 0 | 380.2 |

Each row pools 12 runs with mortality and reproduction enabled. With reproduction off, every ceiling still ends with 48 deaths and 0 survivors on both landscapes. Mean extinction then stays near day 196 on 96 m and day 300 on 192 m. Across all 144 runs, year-2 survivors, maturations and second-generation births remain 0. The latest extinction is day 716, still inside the two-year window that ends on day 790.

The higher ceilings do not give a steady delay. On 96 m with reproduction, the 5.70 kg ceiling raises births from 7 to 13 and leaves one animal alive at day 365; that run ends on day 673. The 6.22 kg ceiling brings mean extinction forward to day 214. On 192 m with reproduction, the 5.70 kg ceiling removes the two year-1 survivors and brings mean extinction forward to day 327. A higher ceiling can therefore increase early intake and grazing pressure without leaving a reachable maintenance meal through the dry season.

A higher intake ceiling is therefore not sufficient for seasonal self-regulation under the current lifecycle rules. The 2.8% ceiling remains an experimental choice. The 16 m default, maturation cost and 14-day starvation rule stay unchanged. The [tissue-reserve check](TissueReserve.md) later found that reserves of 5%, 10% and 15% still leave every two-year herd extinct.

Regenerate the [run summaries](intake_ceiling.csv) with `python3 -m landscape.intake_ceiling`.
