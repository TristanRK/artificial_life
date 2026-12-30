# Development log

## 18 December 2026

- Preserved the historical prototypes and handover. Created the phase-0a/engine-benchmarks branch.
- Baseline checkpoint 65d5091 includes the scientific principles and first workload. Replaced restricted macOS time measurements with per-child wait4.
- Added controlled integer workloads with independent site updates, threaded execution and a periodic spatial comparison. Used an isolated environment for Numba and SciPy.
- Numba inferred an optional index for dictionary get. Explicit membership and indexing keep hash chain indices integral.

## Phase 0B · 18 December 2026

Specified a flat dryland reference system and a separate seasonal extension.
Checked the equilibrium and discrete spatial modes with NumPy. Proposed
2 m cells and subdaily integration to resolve water diffusion and patch scales.
Review before Phase 1.

## Phase 1 · 18 December 2026

Added a C++17 periodic stepper, NumPy interface, daily budgets, branches,
checkpoint replay, verification and a standalone viewer of the four pilot
arms. Seven unit tests and all three mode tests passed. Checked 108 embedded
PNG images and exercised viewer controls with a simulated DOM in Node.

## Phase 2B · 18 December 2026

Built the local live laboratory ahead of the extended Phase 2A experiments.
FastAPI serves a React/TypeScript client using WebSockets and WebGL2 with
a Canvas fallback. Added a paired control, reversible rainfall settings,
periodic brushes, external resource accounting and local session saves.
Verified nine Python tests and a Chrome playback, editing and reload test.

## Phase 2B.1 · 18 December 2026

Replaced the 26 g/m² ceiling with adjustable map scales, marked clipping,
and added temporal references, daily change, biomass classes, local SD,
water limitation and flux diagnostics. Added optional seeded patch mortality,
spatially variable rainfall and timed drought. Legacy checkpoints remain
readable. The launcher uses port 8732 to preserve the previous running lab.
Eleven Python tests, the renderer regression and Chrome smoke test passed.

## Phase 2A · 20 December 2026

Added headless persistence, drought, history, cycle and domain checks plus
report generation. Completed numerical trials and reviewed maps. Raw runs
stay local. No changes to the engine or interactive application.

## 20 December 2026 · Seasonal design

Added a resumable paired L02 runner and audited report generation.
Added standalone H01 equations and 17-year column fixtures. All 16 tests
passed. The reference engine and live lab remain unchanged.

## 20 December 2026 · Phase 2C.2

Added a separate C++ surface router, Python catchment model and live water
workspace on port 8733. All 21 tests and both Chrome workflows passed.

## Phase 2C.3 · 20 December 2026

Added seasonal weather, daily CSV replay, forecasts and timed rain exclusion.
H03 reads H02 saves. The new build runs on port 8734. Verified 25 Python
tests, both Chrome checks and the [paired experiment](landscape/seasonal/H03.md).

## Phase 2C.4 · 20 December 2026

Added opt-in plant competition, reserves, dormancy, litter, map comparisons and H04 saves on port 8735. Verified 30 Python tests, both browser checks and the three soil layouts.

## Phase 2C.4b.2 · 20 December 2026

Added reusable scenarios, root compensation, evaporation priority, numerical checks and annual indicators. The default application keeps its existing rules. Verified 39 tests and identical repeat output for the main sweep.

## Phase 2C.4b.4 · Spatial routing

Added the C++ sheet solver and matched-area benchmarks. All 49 tests pass. Strict integration is the experimental default. See the [limits of relaxed stepping](landscape/seasonal/H04b4.md).

## Phase 2C.4b.5 · Timed storms

Added timed rain, interval infiltration and hydrographs. Optimised sparse routing. All 56 tests passed. Results and limitations are in the [storm guide](landscape/seasonal/H04b5.md).

## 21 December 2026 · H04b.6

Added opt-in soil columns, drainage, texture scenarios and a held-out ponded infiltration check. All 62 tests passed. See [H04b.6](landscape/seasonal/H04b6.md).

## 21 December 2026 · H04b.7

Added curve validation, SWIG extraction, ponded model fitting, repeated-storm checks and plots. 67 tests passed.

## 21 December 2026 · H04b.8

Added grouped SWIG endpoint extraction, duplicate checks, location and country holdouts and a California unit audit. All 70 tests passed.

## 21 December 2026 · Phase 2C.4b.9

Added optional fixed soil maps, paired scenario runs, occupancy maps and baseline checks. All 75 tests passed. The ten-year sweep reproduced all 285 earlier annual records through year five.

## 21 December 2026 · Phase 2C.4b.10

Added paired valley sessions, linked maps and annual records. Moved the launcher to port 8740 to avoid older running servers. All 77 Python tests, TypeScript build and three Chrome workspace checks passed.

## 21 December 2026 · Phase 2C.5

Added optional seed production, dispersal, establishment and clearance in the paired valley. Verified 80 Python tests, frontend build and the paired Chrome test.

## 21 December 2026 · Phase 2C.5b

Added variable clearing masks, selective exclusion of external seeds and paired recruitment diagnostics. All 82 tests passed. The original 4 × 4 experiment matched across 81 year ends.

## 21 December 2026 · Phase 2C.5c

Added two survival maps, linked pool inspection and paired seed exclusion. The build, Chrome valley checks, cohort replay and all 85 Python tests passed.

## 21 December 2026 · Phase 2C.5d

Added optional group and cell strategy overrides, biomass flux collection and budget verification. All 89 tests passed. Baseline pools matched archived observations at five dates.

## 21 December 2026 · Phase 2C.5e

Added matched resident-removal branches, texture contrasts and a year-ten figure. All 91 tests passed and 60 archived annual comparisons matched. Lab defaults unchanged.

## 21 December 2026 · Phase 2C.5f

Added optional deep shade and uptake switches, layer-specific water observation, fixed shoot replay and a 25-year comparison. All 94 tests passed. The prior 360 mixed and solo texture records matched. Lab defaults unchanged.

## 21 December 2026 · Phase 2C.5g

Added masked moisture overrides, shoot removal sensitivity, seasonal reserve checks and replay validation. All 98 tests passed. Interactive defaults unchanged.

## 21 December 2026 · Phase 2C.5h

Added optional daily regrowth conditions, calendar experiments and paired decade validation. All 102 tests passed. The default replay matched 90 archived annual records.

## 21 December 2026 · Phase 2C.5i

Parameterised the non-consuming water probe and added matched upper-layer controls, annual budgets and replay checks. All 106 tests passed. Archived default and reference counts matched across 360 valley years.

## 21 December 2026 · Phase 2C.5j

Added matched cell histories, deep-only controls, disturbance branches, maps and replay checks. All 109 tests passed and 60 archived valley years matched.

## 21 December 2026 · Field comparison

Added a paired rainfall and clipping benchmark with published treatment means, explicit forcing assumptions and scenario ranges. All 112 tests passed.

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

[Corridor resilience](landscape/seasonal/CorridorResilience.md) · Added paired arrival controls, repeated droughts, root allocation treatments, equal-budget restoration layouts and grid shifts. All 172 tests passed.

## 2026-12-22 · Phase 2C.6

[Two-species competition](landscape/seasonal/Competition.md) · Added optional shared canopy and water inputs to hybrid patches, two strategy experiments and four regression tests. Application defaults remain unchanged.

## 2026-12-22 · Phase 2C.6a

[Rarity and resident history](landscape/seasonal/Rarity.md) · Added disconnected replicate networks, reciprocal introductions and configurable bud allocation. All 181 tests passed.

## 2026-12-22 · Phase 2C.6b

[Storage scaling](landscape/seasonal/Scaling.md) · Added optional shoot-supported investment targets, drought and subdivision controls, and reciprocal introductions. All 185 tests passed.

## 2026-12-22 · Phase 2C.6c

[Bud resolution](landscape/seasonal/BudResolution.md) · Added opt-in developing-tissue upkeep, demographic sensitivity trials and five tests. All 190 tests passed.

## 2026-12-22 · Phase 2C.6d

[Population identity](landscape/seasonal/PopulationIdentity.md) · Added matched starting bud partitions and daily checks of pooled versus unlabelled state. All 194 tests passed.

## 2026-12-22 · Phase 2C.6e

[Spatial representation](landscape/seasonal/SpatialRepresentation.md) · Added the spatial comparison, overlap mapping, deterministic control, figure and five tests. All 199 tests passed. Application defaults unchanged.

## 2026-12-22 · Phase 2D.1

[Plant and water exchange](landscape/seasonal/Integrated.md) · Added continuous plant exchange, versioned checkpoints and paired rain experiments. All 206 tests passed including legacy, bare and resumed runs.

## 2026-12-22 · Phase 2D.2

[Seasonal competition](landscape/seasonal/SeasonalCompetition.md) · Added simultaneous two-layer competition, strategy-aware checkpoints and matched root controls. All 212 tests passed and 132 fast-only season ends reproduced exactly.

## 2026-12-22 · Phase 2D.3

[Spatial recovery](landscape/seasonal/Recolonisation.md) · Added opt-in runners, seed dispersal, arrival barriers, costs and version 3 checkpoints. All 218 tests passed. Existing movement defaults remain off.

## 2026-12-22 · Phase 2D.4

[Ecosystem lab](landscape/seasonal/EcosystemLab.md) · Added paired ecosystem sessions, map brushes, seasonal controls, checkpoint pairs and graphs. All 221 Python tests, production build, ecosystem and pilot browser tests passed.

## 2026-12-22 · Phase 2D.5

[Integrated readiness](landscape/seasonal/Readiness.md) · Lossless packed frames, matched backend timings and paired replay across three grids. Production build, Chrome and 223 Python tests passed.

## 2026-12-23 · Phase 3A

[Stationary grazing](landscape/seasonal/Grazing.md) · Added individual feeding, shared forage allocation, energy and waste records, paired experiments and grazing checkpoints. All 231 tests passed.

## 2026-12-23 · Phase 3B

[Autonomous foraging](landscape/seasonal/Foraging.md) · Added synchronous movement, local perception, exploration, travel budgets and replay. All 236 tests passed and the Phase 3A stationary records reproduced exactly.

## 2026-12-23 · Phase 3C

[Hunger and foraging](landscape/seasonal/Hunger.md) · In 504 headless runs, protected travel energy reduced crowded directed deficits across all 24 matched pairs. Keep adaptive behaviour experimental. Test body condition and recovery next.

## 2026-12-23 · Phase 3D.1

[Body condition](landscape/seasonal/Condition.md) · Optional tissue reserves support movement, maintenance and recovery. Twelve controlled ration trials show sensitivity to reserve size. Validate recovery rates before mortality.

## 2026-12-23 · Phase 3D.2

[Recovery sensitivity](landscape/seasonal/Recovery.md) · Raising the refeeding intake ceiling by 10% shortened recovery from 130 to 78 days. Adult wildebeest calibration remains open.

## 2026-12-23 · Phase 3D.3

[Seasonal recovery](landscape/seasonal/SeasonalRecovery.md) · In 108 matched runs, a higher intake ceiling increased temporary recovery for lone grazers. Groups of four and twelve ended with exhausted tissue stores across all ceilings.

## 2026-12-23 · Phase 3D.4

[Seasonal entry dates](landscape/seasonal/RecoveryEntryDates.md) and [landscape size](landscape/seasonal/RecoveryLandscapeSize.md) · Entry date strongly changed recovery for lone grazers. Early shortages eased at fixed count on a larger landscape and persisted at fixed density.

## 2026-12-23 · Annual grazing

[Annual grazing](landscape/seasonal/AnnualGrazing.md), [returning rains](landscape/seasonal/ReturningRains.md) and [travel reserve](landscape/seasonal/AnnualTravel.md) · All 624 grazers reached the tissue floor. Protecting travel energy reduced unpaid maintenance but did not restore 90% tissue condition within the year.

## 2026-12-23 · Phase 3E

[First release plan](FIRST_RELEASE_PLAN.md) · Integrated grazer trials into the Ecosystem pair with shared checkpoints, plant-only save loading and rough paired timings.

## 2026-12-23 · Phase 3F

Showed released grazers on both Ecosystem maps and added release controls. Browser checks covered movement, comparison with the ungrazed control, save and replay.

## 2026-12-23 · Phase 3G

Added individual grazer inspection and 14-day feeding history. The launcher now skips stale local servers and opens the current Ecosystem protocol.

## 2026-12-23 · Phase 3H

Added optional starvation mortality, energy-funded births and food-funded maturation. Checkpoints preserve deaths, births and juvenile state. Seasonal self-regulation remains open.

## 2026-12-23 · Phase 3I

[Grazer performance](landscape/seasonal/GrazerPerformance.md) · Profiled paired grazer workloads and compressed checkpoints. The largest measured save fell by 86%.

## 2026-12-23 · Phase 3J

Refined starter documentation, launcher checks and shared-cell grazer inspection. Animals that occupy one cell now fan out, and the inspector can select the other grazers in that cell.

## 2026-12-23 · Version 0.1 acceptance

The user accepted Version 0.1 on 23 December 2026 after walking the app.

## 2026-12-23 · Version 0.2

[Two-year persistence](landscape/seasonal/Multiyear.md) · Followed the experimental grazer lifecycle for a second year. No herd survived, no juvenile matured and the two first-year survivors died without breeding.

## 2026-12-23 · Version 0.2 diagnosis

[Juvenile failure](landscape/seasonal/JuvenileFailure.md) · Traced seasonal juvenile growth and recovery. Dry-season cells empty, maintenance meals sit beyond the 16 m range, and depleted animals cannot recover.

## 2026-12-23 · Version 0.2 travel range

[Travel-range sensitivity](landscape/seasonal/TravelRange.md) · Compared 16, 32, 48 and 64 m vision and travel on the two-year lifecycle. No range produced a surviving herd or a maturation. The 16 m default remains.

## 2026-12-23 · Version 0.2 forage recovery

[Forage recovery](landscape/seasonal/ForageRecovery.md) · Longer travel lets grazers consume previously unreachable meals. At collapse the remaining forage is usually spread below a maintenance ration.

## 2026-12-23 · Version 0.2 dry-season budget

[Dry-season budget](landscape/seasonal/DrySeasonBudget.md) · Compared dry-season intake with shoot change on grazed and ungrazed branches. Shoots fall through the dry season even without grazers. Herds still die while ungrazed controls hold maintenance meals.

## 2026-12-23 · Version 0.2 wet-season budget

[Wet-season budget](landscape/seasonal/WetSeasonBudget.md) · Compared wet-season intake with shoot change after day 60. On 96 m, four founders consume the seasonal shoot stock and meal cells collapse before the dry season. The 192 m founders all survive that window.

## 2026-12-23 · Version 0.2 founder count

[Founder-count sensitivity](landscape/seasonal/FounderCount.md) · Compared one founder with four under the 16 m default. One founder survives the wet season and still dies in the first dry season. No run kept a grazer alive for two years.

## 2026-12-23 · Version 0.2 one-founder travel

[One-founder travel](landscape/seasonal/LoneTravel.md) · Repeated the one-founder runs at 64 m. The longer step lets the animal consume the remaining meals. No lone founder reached day 425. The 16 m default remains.

## 2026-12-23 · Version 0.2 rain meal recovery

[Rain meal recovery](landscape/seasonal/RainMealRecovery.md) · Followed the late 192 m founders through the second-year rains. Forage returns after death. No founder reaches a maintenance meal before starvation.

## 2026-12-23 · Version 0.2 partial rain intake

[Partial rain intake](landscape/seasonal/PartialRainIntake.md) · Traced the two 64 m founders that still held tissue at day 365. They reach the richest cell in range, eat less than a maintenance meal, spend tissue, and then cannot move.

## 2026-12-23 · Version 0.2 shoot spread

[Shoot spread](landscape/seasonal/ShootSpread.md) · Compared cell forage on the grazed, ungrazed and stopped-grazing branches. Spread is common to all three. Meal-sized peaks remain only where grazing has not cut them.

## 2026-12-23 · Version 0.2 cell recovery

[Cell recovery](landscape/seasonal/CellRecovery.md) · Tracked the day-365 richest cell through the meal crossing. Stopped grazing lets that cell gain about 0.09 kg a day. The founders die before the cell reaches 4.42 kg.

## 2026-12-23 · Version 0.2 floor occupancy

[Floor occupancy](landscape/seasonal/FloorOccupancy.md) · Followed each founder after the tissue floor. The animal stays in the cell it last emptied, while the later meal forms in another cell after death.

## 2026-12-23 · Version 0.2 later meal range

[Later meal range](landscape/seasonal/LaterMealRange.md) · Measured later meal cells from each trapped cell against 64 m and the 16 m default. No meal exists while the founders live. The first grazed meals lie outside 64 m.

## 2026-12-23 · Version 0.2 starvation duration

[Starvation duration](landscape/seasonal/StarvationDuration.md) · Compared 7, 14, 28 and 42 day starvation windows on the two-year lifecycle. No duration produced a surviving herd or a maturation. The 14-day default remains.

## 2026-12-24 · Version 0.2 intake ceiling

[Intake ceiling](landscape/seasonal/IntakeCeiling.md) · Compared 5.18, 5.70 and 6.22 kg/day intake ceilings on the two-year lifecycle. No ceiling produced a surviving herd or a maturation. The 2.8% default remains.

## 2026-12-24 · Version 0.2 tissue reserve

[Tissue reserve](landscape/seasonal/TissueReserve.md) · Compared 5%, 10% and 15% tissue reserves on the two-year lifecycle. No reserve produced a surviving herd or a maturation. The 10% default remains.

## 2026-12-24 · Version 0.2 maturation cost

[Maturation cost](landscape/seasonal/MaturationCost.md) · Compared 6, 12 and 24 MJ/kg growth costs on the two-year lifecycle. No cost produced a surviving herd or a maturation. The 12 MJ/kg default remains.

## 2026-12-24 · Version 0.2 juvenile appetite

[Juvenile appetite](landscape/seasonal/JuvenileAppetite.md) · Compared 1.0, 1.4 and 1.8 juvenile appetite multipliers on the two-year lifecycle. No multiplier produced a maturation. Multiplier 1.0 left three juveniles alive at day 790. The 1.4 default remains.

## 2026-12-24 · Version 0.2 appetite survivors

[Appetite survivors](landscape/seasonal/AppetiteSurvivors.md) · Diagnosed the three juveniles that remain at day 790 under multiplier 1.0. Each is left alone after the rest of the herd dies. The 1.0 ceiling cannot mature a juvenile before day 790. The 1.4 default remains.

## 2026-12-24 · Version 0.2 appetite follow-up

[Appetite follow-up](landscape/seasonal/AppetiteFollow.md) · Followed the three 1.0 survivors past day 790. None matures. All three die of starvation, on days 800, 1111 and 1125. The 1.4 default remains.

## 2026-12-24 · Version 0.2 newborn scale

[Newborn scale](landscape/seasonal/NewbornScale.md) · Compared 10%, 20% and 40% newborn scales on the two-year lifecycle. No scale produced a surviving herd or a maturation. The 20% default remains.

## 2026-12-24 · Version 0.2 growth cap

[Growth cap](landscape/seasonal/GrowthCap.md) · Compared 0.25, 0.5 and 1.0 kg/day growth caps on the two-year lifecycle. No cap produced a surviving herd or a maturation. The 0.5 kg/day default remains.

## 2026-12-24 · Version 0.2 residual biomass

[Residual biomass](landscape/seasonal/ResidualBiomass.md) · Compared 5, 10 and 20 g/m² residual floors on the two-year lifecycle. No floor produced a surviving herd or a maturation. The 10 g/m² default remains.

## 2026-12-24 · Version 0.2 residual juveniles

[Residual juveniles](landscape/seasonal/ResidualJuveniles.md) · Diagnosed the three juveniles that remain at day 425 under the 20 g/m² floor. Each survives the first dry season alone, then starves in the second dry season without maturing. The 10 g/m² default remains.

## 2026-12-24 · Version 0.2 shoot growth

[Shoot growth](landscape/seasonal/ShootGrowth.md) · Compared half, default and double shoot-growth rates on the two-year lifecycle. No rate produced a surviving herd or a second-generation birth. Double growth produced two maturations. The default rates remain.

## 2026-12-24 · Version 0.2 doubled-growth adults

[Doubled-growth adults](landscape/seasonal/DoubledGrowthAdults.md) · Diagnosed the two adults that mature under double shoot growth. Each holds breeding condition for only 12 or 10 days, then starves without a second-generation birth. The default shoot-growth rates remain.

## 2026-12-24 · Version 0.2 breeding window

[Breeding window](landscape/seasonal/BreedingWindow.md) · Compared 30, 60 and 120 day breeding-condition windows on the two-year lifecycle. No window produced a surviving herd, a maturation or a second-generation birth. The 60-day default remains.

## 2026-12-24 · Version 0.2 tissue energy

[Tissue energy](landscape/seasonal/TissueEnergy.md) · Compared tissue energy density and storage efficiency on the two-year lifecycle. No tested value produced a surviving herd, a maturation or a second-generation birth. The 26.36 MJ/kg density and 0.7 efficiency remain.

## 2026-12-24 · Version 0.2 plant rates

[Plant rates](landscape/seasonal/PlantRates.md) · Compared water demand, stress loss and reserve allocation on the two-year lifecycle. No tested rate produced a surviving herd, a maturation or a second-generation birth. The default plant rates remain.

## 2026-12-24 · Version 0.2 field calibration

[Field calibration](landscape/seasonal/FieldCalibration.md) · Compared the kept experimental defaults with retrieved stocking and field sources. Female mass, maintenance, reference intake and digestibility match the stocking table. Newborn mass, the growth cap and the Hatfield harvests do not match. The defaults remain.

## 2026-12-30 · Version 0.2 harvest recovery

[Harvest recovery](landscape/seasonal/HarvestRecovery.md) · Raised plant growth until the current-rule Hatfield harvest mean matched the field mean, then repeated the two-year lifecycle. No herd survived, and floor meals remained mostly outside 16 m. The defaults remain.
