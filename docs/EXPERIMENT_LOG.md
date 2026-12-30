# Experiment log

## Phase 0A · 18 December 2026 · Apple M1, 8 GB

[Baseline](ARCHITECTURE_DECISIONS.md) measured sequential grazing and whole
process costs. [Round two](../benchmarks/advanced/README.md) isolates decisions
and neighbourhood queries. Run report.py for all warm medians from the
[decision timings](../benchmarks/advanced/timings.json) and
[spatial timings](../benchmarks/advanced/spatial.json).

Milliseconds per pass, median of five after warmup. Each row uses four
evaluations per site. All 56 configurations across 14 cases agreed on
weighted checksums across implementations and worker counts for each input.

| Sites | Mode | Workers | C++ | Rust | Julia | Numba |
|---:|---|---:|---:|---:|---:|---:|
| 4M | Environment | 1 | 65.57 | 69.60 | 66.14 | 84.69 |
| 1M | Environment | 1 | 16.41 | 17.20 | 16.57 | 21.27 |
| 1M | Environment | 8 | 3.77 | 3.99 | 3.35 | 4.41 |
| 1M | With animals | 1 | 31.75 | 32.11 | 35.45 | 45.00 |
| 1M | With animals | 2 | 15.91 | 18.08 | 20.33 | 22.58 |
| 1M | With animals | 4 | 8.52 | 9.18 | 11.76 | 11.40 |
| 1M | With animals | 8 | 6.78 | 7.55 | 7.13 | 9.93 |

Spatial build plus queries in milliseconds, median of three. Per-point counts
matched for all available methods, including the periodic boundary fixture.

| Points / width | Grid | Hash | Tree | Brute force |
|---|---:|---:|---:|---:|
| 1k / 32 | 0.186 | 0.439 | 1.79 | 3.34 |
| 10k / 100 | 2.36 | 4.65 | 23.96 | 333.96 |
| 100k / 316 | 26.64 | 52.23 | 292.89 | skipped |
| 1M / 1000 | 404.40 | 1282.06 | 3831.96 | skipped |
| 10k / 2000 | 2.10 | 4.06 | 17.49 | 333.70 |

Different implementations and workloads make addition of these times invalid.
The uniform grid's advantage over brute force motivates early spatial indexing.
Confirm under clustering before projecting population limits.

## Phase 0B · 18 December 2026

[Linear analysis for L01](landscape/EXPERIMENTS.md) predicts spatial growth
only with both mechanisms enabled. At 1 m and 2 m, a fastest mode is (5,7)
with rate +0.026401/day. Numerical verification and nonlinear trials are pending.

## Phase 1 · L01 pilot · 18 December 2026

[Viewer](landscape/Pilot.html) · [Reproduce](../landscape/README.md)
· [Protocol](landscape/EXPERIMENTS.md)

The single-mode log amplitude slopes over days 40–100 passed the 2% gate.
The day-30 checkpoint reproduced day 100 fields and history exactly at 2 m
and 128 steps/day.

| Cell m | Steps/day | Expected /day | Observed /day |
|---:|---:|---:|---:|
| 2 | 128 | 0.02639828 | 0.02639803 |
| 2 | 256 | 0.02639964 | 0.02639939 |
| 1 | 512 | 0.02640032 | 0.02640035 |

Seed 0 started with biomass SD 0.023026 g/m². Day 365 results follow.
The four concurrent runs took about 51 seconds on this machine including
snapshot writes. Timing includes contention from verification jobs.

| Infiltration | Surface transport | Mean biomass g/m² | Spatial SD g/m² |
|---|---|---:|---:|
| Plant dependent | On | 10.247245 | 8.648269 |
| Fixed | On | 4.000000 | 0.00001511 |
| Plant dependent | Off | 4.000000 | 0.000000123 |
| Fixed | Off | 4.000000 | 0.00001511 |

Fixed infiltration keeps surface water uniform, so its two controls agree.
In the full treatment radial bin 9 led at days 100 and 365. The 44.44 m
bin spacing is consistent with the predicted 46.5 m mode given rounding.
Bins 7–10 contained 45.9% of nonzero biomass power at day 365.
Peak absolute cumulative mean residuals across arms were under 1.9e−12 mm
and 8.0e−13 g/m². All step residuals were under 2e−17 in respective units.

One paired seed demonstrates amplification under the specified rules.
Persistence, sensitivity to discretisation in nonlinear runs, regional
validity and generality across seeds remain open.

## Phase 2A · 20 December 2026

[Persistence, drought and rainfall histories](landscape/results/README.md)
includes all 40 L01 runs, 12 refinement runs, paired drought branches,
two rainfall cycle speeds, and a larger-domain check. The 800 m dominant
spacing exceeded the sensitivity flag. History affected the spatial state
at 1.30 mm/day even after 2,000 days at common forcing.

## 20 December 2026 · Phase 2A.1 and 2C design

[L02](landscape/drought/README.md) extended drought recovery to three years
on ten landscapes. The [H01 column check](landscape/seasonal/README.md)
tested two rainfall schedules, three soil profiles and two uptake profiles
under ordinary and failed seasons. These are separate models.

## 20 December 2026 · H02

[Routing checks and ridge intervention](landscape/seasonal/H02.md)
cover the slope, basin and valley. The day-11 ridge experiment increased
peak pond depth while changing total surface export very little.

## H03 · 20 December 2026

[Paired rain exclusion](landscape/seasonal/H03.md) removed 190.037 mm in
60 days. Year-end storage remained 2.037 mm lower in the affected valley.

## H04 · 20 December 2026

[Paired seasonal biology](landscape/seasonal/H04.md) compares uniform, mixed and shuffled soils. The year-end shoot difference reverses sign at low mass in all three trials.

## H04 coexistence · 20 December 2026

[Five weather seeds and paired introductions](landscape/seasonal/coexistence.md) show deep-root dominance. Shallow plants also decline alone. Test root-dependent regrowth separately from water uptake before H05.

## Phase 2C.4b · 20 December 2026

[Root mechanism experiment](landscape/seasonal/H04b.md) isolated root allocation during uptake as the main driver of shallow decline in the test valley. Both archived controls reproduced across 15 years.

## H04b.2 · 20 December 2026

[Robustness sweep](landscape/seasonal/H04b2.md) found persistent shallow biomass with partial water substitution. Temporal and spatial convergence remain open.

## H04b.3 · Root-limited extraction

[Matched establishment trials](landscape/seasonal/H04b3.md) show that both groups can persist after simultaneous planting while shallow introductions fail against established deep plants.

## H04b.4 · Spatial hydrology

[Matched valley and ponding tests](landscape/seasonal/H04b4.md) show improved agreement across grids in a smooth valley. Strict stepping remains expensive on irregular pools.

## H04b.5 · Timed storms

[Equal rainfall experiments](landscape/seasonal/H04b5.md) found strong sensitivity to duration and assumed soil entry rate. Downstream infiltration and next-day ponding verified.

## H04b.6 · 21 December 2026

[Texture-based soil storage and field comparison](landscape/seasonal/H04b6.md) found strong sensitivity to the soil entry equation. One fitted field curve shows substantial early-time error.

## H04b.7 · 21 December 2026

[Transient comparison](landscape/seasonal/H04b7.md) used ten SWIG tests and 54 synthetic storm pairs. Location transfer remains poor for all three models.

## H04b.8 · 21 December 2026

[Location transfer](landscape/seasonal/H04b8.md) compared 516 one-hour double-ring tests. Density and carbon together improved predictions on 278 matched tests. Sensitivity to sample coverage limits generalisation.

## 21 December 2026 · H04b.9

[Matched soil scenarios](landscape/seasonal/H04b9.md) covered 57 ten-year runs. Moderate patchiness expanded deep coverage in all nine year-ten comparisons. Shared area increased in none. Imposed compaction raised annual outlet export by 30–42 mm across three climates.

## 21 December 2026 · H04b.10

[Interactive verification](landscape/seasonal/H04b10.md) reproduced ten annual records for each seed-zero patch and reference world. The 12 × 12 paired benchmark took 1.189 seconds per year including frame encoding.

## 21 December 2026 · Phase 2C.5

[Gap recovery](landscape/seasonal/Recovery.md) compared 27 decade runs. With movement the deep group occupied every cleared cell by year four across all nine combinations. Shallow recruitment was transient.

## 21 December 2026 · Phase 2C.5b

[Persistence experiments](landscape/seasonal/Recruitment.md) compared three gap sizes across nine paired settings. Only combined extra rain and deep-group removal kept any newly occupied shallow cells above threshold at year end (13/37).

## 21 December 2026 · Phase 2C.5c

[Shallow tissue survival](landscape/seasonal/Dormancy.md) tracked 37 cells. Six recovered locally before the next pulse. By year-four end 20 exceeded threshold with normal recruitment and zero with recruitment blocked.

## 21 December 2026 · Phase 2C.5d

[Seasonal biomass accounting](landscape/seasonal/PlantBudget.md) compared six strategies across 37 shallow recruit cells. Storing 40% of production retained ten occupied cells at year four and zero at year five.

## 21 December 2026 · Phase 2C.5e

[Niche and introduction trials](landscape/seasonal/Niches.md) covered 900 simulated years. With residents kept, deep newcomers exceeded their dose in 254/292 eligible cells and shallow newcomers in 0/2093.

## 21 December 2026 · Phase 2C.5f

[Canopy and water replay](landscape/seasonal/Facilitation.md) required both effects for shallow occupancy through year five at the original starting masses. The original 31 shared cells all lost above-threshold shallow occupancy by year eleven.

## 21 December 2026 · Phase 2C.5g

[Moisture schedule swaps](landscape/seasonal/RegrowthTiming.md) reversed year-five occupancy in all six valleys. Under deep uptake the permissive replay reduced occupancy from 185 to zero. Without uptake the restrictive replay increased occupancy from zero to 333.

## 21 December 2026 · Phase 2C.5h

[Timing and water access](landscape/seasonal/RegrowthRules.md) compared 96 five-year histories and extended 18 access histories. Standard year-ten occupancy was 77 cells under access and 31 under default. The longer season retained none under either rule.

## 21 December 2026 · Phase 2C.5i

[Water-access sensitivity](landscape/seasonal/AccessRobustness.md) covered 120 histories and 1,440 simulated years. Seven shallow cells remained at year 20 under the two-layer reference, all in patchy valleys and none shared with the deep group.

## 21 December 2026 · Phase 2C.5j

[Refuge tracking](landscape/seasonal/Refuges.md) reproduced the seven original cells and found 14 more observations. All were on silt. Deep plants persisted alone at 18 of 20 shallow-only sites. The year-20 water differences followed deep decline at the original seven.

## 21 December 2026 · External grassland comparison

[Hatfield](landscape/seasonal/FieldRealism.md) compared 768 synthetic histories with 16 published grass harvest means. Mean absolute error was 58.9 g/m² for the current rule and 56.8 for access.

## 2026-12-21 · Phase 2C.5k

[Environmental reconstruction](landscape/seasonal/Environment.md) adds daily weather preparation, paired Hatfield harvest runs and a separate Stillwater soil moisture replay. Daily reference demand increased errors over fixed demand at both sites. Check soil storage and drainage before calibrating plants.

## 2026-12-21 · Phase 2C.5l

[Stillwater water partition](landscape/seasonal/Partition.md) traces two seasons of layer balances. Rapid initial drainage precedes large deep storage errors. Lowering shared conductivity also reduces infiltration. Isolate drainage before changing biology.

## 2026-12-21 · Phase 2C.5m

[Retention trials](landscape/seasonal/Retention.md) compare four single-column alternatives against the existing control. Bidirectional flow improves shallow estimates but worsens deep silt error. Keep application defaults unchanged and reserve Stillwater 2024 for evaluation.

## 2026-12-21 · Phase 2C.5n

[Stillwater boundary experiments](landscape/seasonal/Boundaries.md) compare warm-up, subsoil, resolution and groundwater assumptions. Restricted drainage reduced deep error in every matched pair. Verify site properties before adoption. Application defaults and the 2024 reserve remain untouched.

## 2026-12-22 · Phase 2C.5o

[Stillwater validation](landscape/seasonal/SiteValidation.md) failed the deep persistence criterion in 2020. Missing May 1 measurements limited 2024 to an exploratory replay. Keep application defaults unchanged.

## 2026-12-22 · Phase 2C.5p

[Deep water deficit audit](landscape/seasonal/Deficit.md) attributes most baseline loss to uptake. Even with all roots disabled, net upward transfer and drainage remove 100.61 mm. Examine evaporation and surface drying next. Defaults unchanged.

## 2026-12-22 · Phase 2C.5q

[Surface drying experiments](landscape/seasonal/Drying.md) show increased plant uptake offsets most evaporation savings. Keep defaults unchanged. Separate immediate water competition from changing canopy in the next experiment.

## 2026-12-22 · Phase 2C.5r

[Plant demand and feedback](landscape/seasonal/PlantDemand.md) show most additional uptake persists under prescribed vegetation. Combined stress controls improve moisture but reduce peak biomass. Keep defaults and audit biomass allocation with matched water windows.

## 2026-12-22 · Phase 2C.5s

[Biomass turnover](landscape/seasonal/Turnover.md) links peak biomass to capacity and late losses to water stress. Reduced stress loss improves summer harvest estimates but worsens spring. Keep defaults and test stress duration next.

## 2026-12-22 · Phase 2C.5t

[Drought stress and recovery](landscape/seasonal/Drought.md) compares seven treatments under prescribed water supply and historical weather. Delayed loss improves summer harvests but worsens spring. Keep defaults and test repeated drought and reserve exhaustion next.

## 2026-12-22 · Phase 2C.5u

[Repeated drought](landscape/seasonal/RepeatedStress.md) reveals recurring reserve depletion and sensitivity of rare-entry results to resident viability. Keep defaults. Investigate tiny dormant pools and extinction before drawing coexistence conclusions.

## 2026-12-22 · Phase 2C.5v

[Viability and dormancy](landscape/seasonal/Viability.md) shows tiny living pools can recover under the existing rule. None of 234 eligible reciprocal checks per policy passed. Keep defaults while investigating viable bud counts and occupied area.

## 2026-12-22 · Phase 2C.5w

[Population scale](landscape/seasonal/PopulationScale.md) compares fractional, individual and counted bud survival and shows sensitivity to occupied area. Keep defaults and test a complete bud cycle next. Restored the original Valley dormancy module and data, separating the 2C.5v maintenance sweep.

## 2026-12-22 · Phase 2C.5x

[Hybrid plant cycle](landscape/seasonal/HybridCycle.md) connects bud construction, dormancy, activation, extinction and physical expansion. Coarse environmental grids can hide wet refuges. Keep application defaults and investigate spatial access and contraction.

## 2026-12-22 · Phase 2C.5y

[Spatial patch network](landscape/seasonal/PatchNetwork.md) separates dormant recovery from recolonisation after forced retreat. Both coarse supply maps lose the corridor. Keep application defaults unchanged.

## 2026-12-22 · Phase 2C.5z

[Corridor resilience](landscape/seasonal/CorridorResilience.md) · Only the continuous strip reconnected during partial watering under either root treatment. At 50 cm strip and water grid width, two offsets succeeded for all seeds and two failed for all seeds.

## 2026-12-22 · Phase 2C.6

[Two-species competition](landscape/seasonal/Competition.md) · Across 168 trials, wet mixtures favoured fast growth. Mosaic outcomes depended on founder distribution. Identical traits still showed a rarity disadvantage.

## 2026-12-22 · Phase 2C.6a

[Rarity and resident history](landscape/seasonal/Rarity.md) · Both arrivals persisted for 30 cycles in the mosaic. Uniform watering favoured fast plants. Splitting identical plants doubled stored reserves at equal shares.

## 2026-12-22 · Phase 2C.6b

[Storage scaling](landscape/seasonal/Scaling.md) · Equal subdivision retained 50 g/m² reserves with scaling. The mosaic reached about 55% fast shoot share from either arrival order.

## 2026-12-22 · Phase 2C.6c

[Bud resolution](landscape/seasonal/BudResolution.md) · Both strategies persisted in all 108 mosaic trials. Maintaining all bud tissue reduced label bias. Long drought recovery depended strongly on bud size.

## 2026-12-22 · Phase 2C.6d

[Population identity](landscape/seasonal/PopulationIdentity.md) · Separate rare plants lost all completed 20 mg buds before drought despite retaining shoots. Passive labels preserved the underlying trajectory.

## 2026-12-22 · Phase 2C.6e

[Spatial representation](landscape/seasonal/SpatialRepresentation.md) · With uniform drought, cell-bound recovery spanned 0.27–269.18 g/m². Fixed territory recovery stayed at 215.60 g/m². Averaging a narrow refuge still changed survival.

## 2026-12-22 · Phase 2D.1

[Plant and water exchange](landscape/seasonal/Integrated.md) · Median peak shoots declined from 175.2 to 8.13 g/m² in the seasonal control. Equal wet-season doses gave 0.0152 g/m² in year two. Daily surplus gave 248.2 g/m².

## 2026-12-22 · Phase 2D.2

[Seasonal competition](landscape/seasonal/SeasonalCompetition.md) · Saver dominated the mixed seasonal valley. With matched year-one states, deeper uptake raised median fast peak shoots from 7.95 to 65.15 g/m². The activation cue alone gave 8.03.

## 2026-12-22 · Phase 2D.3

[Spatial recovery](landscape/seasonal/Recolonisation.md) · Across six weather sequences, both routes restored saver shoots to all 96 cleared cells in year six. Fast shoots exceeded the threshold in only one. The paid barrier prevented all return after clearance.

## 2026-12-22 · Phase 2D.4

[Ecosystem lab](landscape/seasonal/EcosystemLab.md) · The interactive view can reproduce the 12 × 12 clearance protocol and matched two-season rain exclusion. Larger grids change movement range relative to the domain.

## 2026-12-22 · Phase 2D.5

[Integrated readiness](landscape/seasonal/Readiness.md) · All nine paired replays and 120 archived censuses matched. Median conservative cover inside the disturbed square at year-six wet end was 100%, 96.88% and 79.69% across ascending resolutions.

## 2026-12-23 · Phase 3A

[Stationary grazing](landscape/seasonal/Grazing.md) · Across six weather seeds at 10 g/m² stubble, energy demand first went unmet on day 4 or 5 for a lone stationary grazer and day 3 for four sharing one cell. These are demand tests without mortality.

## 2026-12-23 · Phase 3B

[Autonomous foraging](landscape/seasonal/Foraging.md) · Across 24 matched starts with 12 grazers, directed animals shared cells on 35.6% of animal-days versus 17.0% for random movement. The difference persisted with free travel.

## 2026-12-23 · Phase 3C

[Hunger and foraging](landscape/seasonal/Hunger.md) · In 504 headless runs, protected travel energy reduced crowded directed deficits across all 24 matched pairs. Keep adaptive behaviour experimental. Test body condition and recovery next.

## 2026-12-23 · Phase 3D.1

[Body condition](landscape/seasonal/Condition.md) · Optional tissue reserves support movement, maintenance and recovery. Twelve controlled ration trials show sensitivity to reserve size. Validate recovery rates before mortality.

## 2026-12-23 · Phase 3D.2

[Recovery sensitivity](landscape/seasonal/Recovery.md) · Raising the refeeding intake ceiling by 10% shortened recovery from 130 to 78 days.

## 2026-12-23 · Phase 3D.3

[Seasonal recovery](landscape/seasonal/SeasonalRecovery.md) · A higher intake ceiling helped lone grazers recover temporarily. Groups of four and twelve exhausted tissue stores under every tested ceiling.

## 2026-12-23 · Phase 3D.4

[Entry dates](landscape/seasonal/RecoveryEntryDates.md) and [landscape size](landscape/seasonal/RecoveryLandscapeSize.md) · Early shortages eased when area per grazer increased. Late-entry shortages persisted at both widths.

## 2026-12-23 · Annual grazing

[Annual grazing](landscape/seasonal/AnnualGrazing.md), [returning rains](landscape/seasonal/ReturningRains.md) and [travel reserve](landscape/seasonal/AnnualTravel.md) · No grazer regained 90% tissue condition after depletion. Protecting 0.05 MJ reduced unpaid maintenance in 120 of 120 paired runs.

## 2026-12-23 · Phase 3E

Paired 30-day Ecosystem timings on 12, 24 and 48 cell grids were recorded in the [first release plan](FIRST_RELEASE_PLAN.md). Browser rendering and sustained throughput were left for later measurement.

## 2026-12-23 · Phase 3F and 3G

The Ecosystem starter released four grazers, advanced 30 days and compared shoot biomass with the ungrazed control. Inspection then showed 14 completed feeding days for the selected animal.

## 2026-12-23 · Phase 3H

[Starvation](landscape/seasonal/Starvation.md) · Every recorded 365-day run ended with 0 survivors.

[Reproduction](landscape/seasonal/Reproduction.md) · With reproduction on, the 96 m runs recorded 7 births, 53 deaths and 2 survivors; the 192 m runs recorded 45 births, 87 deaths and 6 survivors.

[Maturation](landscape/seasonal/Maturation.md) · A replenished forage control produced a second generation. No juveniles matured in the 365-day seasonal sweep.

## 2026-12-23 · Phase 3I

[Grazer performance](landscape/seasonal/GrazerPerformance.md) · The 48 × 48, 64-grazer, 730-day checkpoint fell from 38.78 MB to 5.40 MB. Simulation time barely changed.

## 2026-12-23 · Phase 3J

Walked the documented grazing, inspection, drought or clearance, and save-restore path from a current server. Sixteen grazers shared cells after 30 days; map inspection now keeps each animal selectable.

## 2026-12-23 · Version 0.2

[Two-year persistence](landscape/seasonal/Multiyear.md) · Across 48 matched runs, every herd went extinct. Reproduction produced 7 births on the 96 m landscape and 46 on the 192 m landscape. Two juveniles survived year 1 and died on days 713 and 716. Maturations remained 0.

## 2026-12-23 · Version 0.2 diagnosis

[Juvenile failure](landscape/seasonal/JuvenileFailure.md) · All 53 juveniles reached the tissue floor and none recovered. At the floor the median nearest maintenance meal was 58 m, against a 16 m travel range. The two juveniles that lived past 347 days still died short of adult mass.

## 2026-12-23 · Version 0.2 travel range

[Travel-range sensitivity](landscape/seasonal/TravelRange.md) · Across 192 matched runs, 32, 48 and 64 m steps increased some birth counts and delayed some extinctions. Year-2 survivors and maturations stayed at 0 for every range.

## 2026-12-23 · Version 0.2 forage recovery

[Forage recovery](landscape/seasonal/ForageRecovery.md) · With reproduction off, 72 of 96 adults at 64 m reached the tissue floor with no 4.42 kg meal left on the grazed landscape. All 96 ungrazed controls still held meals.

## 2026-12-23 · Version 0.2 dry-season budget

[Dry-season budget](landscape/seasonal/DrySeasonBudget.md) · With reproduction off, all 48 runs went extinct. Ungrazed shoots fell from day 180 to day 365 on every landscape. On 192 m at 16 m, median dry intake was 1,193 kg against an ungrazed shoot loss of 3,836 kg. Median grazed meal cells on day 300 were 3, against 40 on the ungrazed branch.

## 2026-12-23 · Version 0.2 wet-season budget

[Wet-season budget](landscape/seasonal/WetSeasonBudget.md) · With reproduction off, 96 m founders at 16 m ate a median 1,478 kg from day 60 to day 180. Median grazed meal cells fell from 144 to 4.5 by day 150 while all four were still alive. All 192 m founders reached day 180.

## 2026-12-23 · Version 0.2 founder count

[Founder-count sensitivity](landscape/seasonal/FounderCount.md) · With reproduction off, all 12 lone founders on each landscape were alive at day 180. Median extinction moved from day 195.5 to day 285.5 on 96 m and from day 298 to day 318 on 192 m. Two-year survivors remained 0.

## 2026-12-23 · Version 0.2 one-founder travel

[One-founder travel](landscape/seasonal/LoneTravel.md) · With reproduction off, a 64 m step left all 24 lone founders dead before day 425. On 192 m, 4 of 12 were alive at day 365, against 1 of 12 at 16 m. On the last dawn, every 64 m landscape held no maintenance meal.

## 2026-12-23 · Version 0.2 rain meal recovery

[Rain meal recovery](landscape/seasonal/RainMealRecovery.md) · Five 192 m founders were alive at day 365. None had a maintenance meal within range on any following dawn. The 16 m founder died on day 372 with the nearest meal still 40 m away. The four 64 m founders died between day 376 and day 386, and the first grazed meal returned between day 400 and day 404.

## 2026-12-23 · Version 0.2 partial rain intake

[Partial rain intake](landscape/seasonal/PartialRainIntake.md) · Weather 0 founders at 64 m ate the richest cell within range on every mobile day. Highest intake was 2.28 kg and 2.67 kg, against a 4.42 kg meal. After the floor, daily intake fell to crumbs and both died on days 384 and 386.

## 2026-12-23 · Version 0.2 shoot spread

[Shoot spread](landscape/seasonal/ShootSpread.md) · At day 365 the ungrazed 192 m control held a 6.03 kg peak and 25 meal cells. The two grazed landscapes held peaks of 2.21 kg and 2.56 kg and no meal cells. Stopping grazing restored a meal only on days 391 and 387, after death on days 384 and 386.

## 2026-12-23 · Version 0.2 cell recovery

[Cell recovery](landscape/seasonal/CellRecovery.md) · The day-365 richest cells held 2.21 kg and 2.56 kg. With grazing stopped they gained a median 0.088 kg and 0.086 kg a day and first held a meal on days 391 and 387, seven days and one day after death. The grazed founders ate those cells on day 366.

## 2026-12-23 · Version 0.2 floor occupancy

[Floor occupancy](landscape/seasonal/FloorOccupancy.md) · After the tissue floor the founders stayed at (13, 8) and (16, 7). Those cells held about 0.03 kg of grazed forage on the last alive dawn. The first stopped meals appeared 97 m and 18 m away, and the first grazed meals appeared 68 m and 79 m away.

## 2026-12-23 · Version 0.2 later meal range

[Later meal range](landscape/seasonal/LaterMealRange.md) · While the founders lived, neither branch held a meal cell. The first grazed meals on days 404 and 400 lay 68 m and 79 m from the trap, outside 64 m. Seed 1's first stopped meals lay 18 m and 40 m away, within 64 m and outside 16 m. Grazed meals first entered 16 m on days 414 and 411, after death.

## 2026-12-23 · Version 0.2 starvation duration

[Starvation duration](landscape/seasonal/StarvationDuration.md) · Across 192 matched runs, 7, 14, 28 and 42 day windows all left year-2 survivors, maturations and second-generation births at 0. Birth and death totals stayed the same at every duration. The latest extinction was day 738.

## 2026-12-24 · Version 0.2 intake ceiling

[Intake ceiling](landscape/seasonal/IntakeCeiling.md) · Across 144 matched runs, ceilings of 5.18, 5.70 and 6.22 kg/day all left year-2 survivors, maturations and second-generation births at 0. With reproduction off, mean extinction stayed near day 196 on 96 m and day 300 on 192 m. The latest extinction was day 716.

## 2026-12-24 · Version 0.2 tissue reserve

[Tissue reserve](landscape/seasonal/TissueReserve.md) · Across 144 matched runs, reserves of 5%, 10% and 15% all left year-2 survivors, maturations and second-generation births at 0. On 192 m with reproduction, year-1 survivors were 1, 2 and 5, and mean extinction moved from day 354 to day 500. The latest extinction was day 750.

## 2026-12-24 · Version 0.2 maturation cost

[Maturation cost](landscape/seasonal/MaturationCost.md) · Across 144 matched runs, costs of 6, 12 and 24 MJ/kg all left year-2 survivors, maturations and second-generation births at 0. On 192 m with reproduction, year-1 survivors were 0, 2 and 3, and mean extinction moved from day 317 to day 427. The latest extinction was day 725.

## 2026-12-24 · Version 0.2 juvenile appetite

[Juvenile appetite](landscape/seasonal/JuvenileAppetite.md) · Across 144 matched runs, multipliers of 1.0, 1.4 and 1.8 all left maturations and second-generation births at 0. Multiplier 1.0 left 3 juveniles alive at day 790 on 192 m. Multipliers 1.4 and 1.8 left year-2 survivors at 0. The latest extinction was day 766.

## 2026-12-24 · Version 0.2 appetite survivors

[Appetite survivors](landscape/seasonal/AppetiteSurvivors.md) · The three 1.0 juveniles grow 13.5 to 31.9 kg of the 148 kg needed, and none reaches 0.5 kg of growth in a day. A replenished 1.0 juvenile needs 949 days to mature. The matched 1.4 juveniles on the same landscapes die on days 303 to 351.

## 2026-12-24 · Version 0.2 appetite follow-up

[Appetite follow-up](landscape/seasonal/AppetiteFollow.md) · Continued past day 790, the three 1.0 juveniles die of starvation on days 800, 1111 and 1125. Peak reference mass is 65.4 to 68.9 kg. No maturation and no birth occur after day 790.

## 2026-12-24 · Version 0.2 newborn scale

[Newborn scale](landscape/seasonal/NewbornScale.md) · Across 144 matched runs, scales of 10%, 20% and 40% all left year-2 survivors, maturations and second-generation births at 0. On 192 m with reproduction, year-1 survivors were 9, 2 and 0, and mean extinction moved from day 552 to day 305. The latest extinction was day 744.

## 2026-12-24 · Version 0.2 growth cap

[Growth cap](landscape/seasonal/GrowthCap.md) · Across 144 matched runs, caps of 0.25, 0.5 and 1.0 kg/day all left year-2 survivors, maturations and second-generation births at 0. On 192 m with reproduction, year-1 survivors were 1, 2 and 0, and mean extinction moved from day 358 to day 332. The latest extinction was day 716.

## 2026-12-24 · Version 0.2 residual biomass

[Residual biomass](landscape/seasonal/ResidualBiomass.md) · Across 144 matched runs, floors of 5, 10 and 20 g/m² all left year-2 survivors, maturations and second-generation births at 0. On 192 m with reproduction, year-1 survivors were 0, 2 and 3, and mean extinction moved from day 343 to day 408. The latest extinction was day 716.

## 2026-12-24 · Version 0.2 residual juveniles

[Residual juveniles](landscape/seasonal/ResidualJuveniles.md) · The three 20 g/m² juveniles grow to 126–145 kg and live 510 to 584 days. Each reaches the tissue floor in the second dry season with a meal 74 to 80 m away, then dies of starvation. None matures.

## 2026-12-24 · Version 0.2 shoot growth

[Shoot growth](landscape/seasonal/ShootGrowth.md) · Across 144 matched runs, half, default and double rates all left year-2 survivors and second-generation births at 0. Double growth produced 2 maturations, on days 639 and 692. Those adults died on days 698 and 742. The latest extinction was day 742.

## 2026-12-24 · Version 0.2 doubled-growth adults

[Doubled-growth adults](landscape/seasonal/DoubledGrowthAdults.md) · Weather 2 seed 1 birth-3 and weather 5 seed 0 birth-7 mature on days 639 and 692. Breeding condition lasts 12 and 10 days, then liquid reserve falls below 75%. Both starve on days 698 and 742, with the nearest meal 80 m and 64 m away at the tissue floor. No second-generation birth occurs.

## 2026-12-24 · Version 0.2 breeding window

[Breeding window](landscape/seasonal/BreedingWindow.md) · Across 144 matched runs, windows of 30, 60 and 120 days all left year-2 survivors, maturations and second-generation births at 0. The 30-day window raised births to 46 and 122. The 120-day window produced 0 births on 96 m and 6 on 192 m. The latest extinction was day 716.

## 2026-12-24 · Version 0.2 tissue energy

[Tissue energy](landscape/seasonal/TissueEnergy.md) · Across 240 matched runs, tissue densities of 13.18, 26.36 and 52.72 MJ/kg and storage efficiencies of 0.35, 0.7 and 1.0 all left year-2 survivors, maturations and second-generation births at 0. The latest extinction was day 749, at efficiency 0.35.

## 2026-12-24 · Version 0.2 plant rates

[Plant rates](landscape/seasonal/PlantRates.md) · Across 336 matched runs, half, default and double water demand, stress loss and reserve allocation all left year-2 survivors, maturations and second-generation births at 0. The latest extinction was day 716.

## 2026-12-24 · Version 0.2 field calibration

[Field calibration](landscape/seasonal/FieldCalibration.md) · Female mass, maintenance, reference intake and digestibility match Shepstone et al. 2025. Newborn mass 37 kg does not match cited births of 21.74–25 kg. The 0.5 kg/day growth cap does not match cited first-year gains of 0.230–0.265 kg/day. Hatfield harvest mean absolute errors remain 58.9 and 56.8 g/m².

## 2026-12-30 · Version 0.2 harvest recovery

[Harvest recovery](landscape/seasonal/HarvestRecovery.md) · Doubling plant growth matches the current-rule Hatfield harvest mean. Across 96 two-year runs, year-2 survivors and second-generation births remain 0. Floor meals stay mostly outside 16 m.
