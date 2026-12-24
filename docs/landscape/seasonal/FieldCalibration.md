# Version 0.2 · Field calibration of the kept defaults

The female stocking estimates match the reference grazer. Several lifecycle and plant defaults do not match the cited field quantities, and several required observations are missing. No default is changed. The plan does not say that a mismatch should replace a kept experimental default, and choosing a replacement would be a judgment call.

This check compares the kept Version 0.2 defaults with sources already cited in the seasonal notes, re-reading each source that could be retrieved. It does not fit parameters or rerun the two-year sweep. The [comparison table](field_calibration.csv) records the model value, the field value when one was retrieved, the source and the outcome.

| Default | Model | Retrieved comparison | Outcome |
|---|---:|---|---|
| Adult mass | 185 kg | Shepstone et al. 2025 female 185 kg; Etosha non-pregnant cows 183 kg | match / near |
| Maintenance | 33.35 MJ/day | Shepstone female 33.35 MJ/day | match |
| Reference intake | 2.39% (4.4215 kg/day) | Shepstone female 2.39% | match |
| Digestibility | 51% | Shepstone female 51%; Etosha intake-and-faeces estimate 53.5% | match / near |
| Intake ceiling | 2.8% (5.18 kg/day) | Above the 2.39% stocking reference | experimental |
| Newborn mass | 37 kg | Kruger births cited as 21.74 kg; Zululand 24–25 kg; Etosha assumed 23 kg | mismatch |
| Growth cap | 0.5 kg/day | Berry applied 0.230 kg/day; cited first-year means 0.242–0.265 kg/day | mismatch |
| Daily step | 16 m | Local feeding decision; field travel is a different quantity | missing daily distance |
| Hatfield harvests | MAE 58.9 / 56.8 g/m² | Magandana et al. 2020 Table 5 | mismatch |

[Shepstone et al. (2025), Appendix 2](https://repository.up.ac.za/server/api/core/bitstreams/428e64c2-a18e-48a6-b00c-76705039abe9/content) gives the female row used by [Phase 3A](Grazing.md): 185 kg, 33.35 MJ/day, dry-matter intake 2.39% and 51% dry-season digestibility. The male row is 235 kg, 39.21 MJ/day and 2.21%. The model keeps one 185 kg grazer. Those stocking figures are estimates, not a longitudinal field series.

[Berry (1980)](https://the-eis.com/elibrary/sites/default/files/downloads/literature/Behavioural%20and%20eco_physiological%20studies%20on%20blue%20wildebeest%20Connochaetes%20taurinus%20at%20the%20Etosha%20National%20Park%20V1.pdf) estimates 4.36 kg dry forage per individual per day across the Etosha population. That remains a scale check against the 4.4215 kg female reference. Table 5.1 gives non-pregnant adult cows at 183 kg and pregnant cows at 223 kg. The model does not change mass in pregnancy. Berry did not weigh Etosha newborns. He cited Kruger births of 21.74 kg and Zululand births of 24–25 kg, then assumed 23 kg. The model newborn is 37 kg. Immobilised yearlings were 107 kg. The model matures at 185 kg. Berry applied a first-year gain of 0.230 kg/day and cited Kruger gains of 0.247 and 0.265 kg/day and Zululand gains of 0.242 and 0.248 kg/day. The model growth cap is 0.5 kg/day. One marked cow had a gestation of about 260 days. The 60-day breeding rule is a condition streak, not a gestation. Berry also reports one bull 15 km from water. That is not a daily feeding distance comparable with the 16 m step.

[Magandana et al. (2020), Table 5](https://doi.org/10.3390/agronomy10111807) gives the Hatfield grass harvests already stored for the [field-realism check](FieldRealism.md). Ambient spring and summer means are 74.4, 216.4, 65.9 and 125.7 g/m². Recomputing the stored comparison gives harvest mean absolute errors of 58.9 g/m² for the current rule and 56.8 g/m² for the access rule. Daily grid rain lowers those errors to 51.2 and 50.2 g/m². Neither plant rule reproduces the harvests.

The National Academies cattle chapter, the wildebeest locomotion PDF and the 1997 Etosha ecology PDF could not be retrieved for this check. Earlier notes quote 6.3 Mcal/kg, 0.379 MJ/km at 220 kg, and seasonal marrow-fat percentages. Those quotes were not rechecked here. Wildebeest tissue composition, storage efficiency, the 10% tissue pool, the 12 MJ/kg growth cost, the 1.4 appetite multiplier, the 14-day starvation window and the 10 g/m² residual have no retrieved field value. Longitudinal adult mass, intake and tissue series are still missing. Daily station weather, exact harvest dates, pre-cut biomass, soil moisture and hydraulic properties are still missing for the plant comparison. Neither density strategy has a measured species identity.

Changing newborn mass, the growth cap, the 16 m step or the plant rates toward a field quantity would be a judgment call. The cited birth masses and first-year gains come from more than one population, the growth cap is a maximum rather than a mean, and the 16 m step was never a daily travel distance. Nearby lifecycle values have already been tested on the two-year sweep without a surviving herd. Version 1.0 owns scientific calibration. The kept defaults stay in place. Competing species stay deferred.

The next step is a decision on those judgment calls, starting with newborn mass and the daily growth cap. That decision is not taken here.

Regenerate the [comparison table](field_calibration.csv) with `python3 -m landscape.field_calibration`.
