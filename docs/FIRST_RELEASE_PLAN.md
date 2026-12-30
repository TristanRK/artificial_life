# Living Landscape first release

**Current work · 30 December 2026** — [Version 0.2 review and implementation plan](VERSION_0_2_PLAN.md). Start at A, scenario parity and forage accounting.

## Architecture review · December 2026

The project is on track toward a spatial ecological laboratory. The usable plant-and-water app already offers seasonal weather, competing plant strategies, dispersal, interventions and paired checkpoints. Grazer experiments established movement, feeding, tissue reserves and energy accounting. The next release brings those capabilities together in the existing Ecosystem view.

The current code is a hybrid. C++ supplies native landscape and water-routing components. Python owns the integrated reference model, animal rules and experiment orchestration. React and TypeScript present snapshots through the lab server. Keep that boundary and profile the integrated workload before moving expensive operations into C++. The current setup needs one authoritative update sequence and checkpoint per world, plus a clear separation between reusable species parameters and individual state. Legacy prototypes remain useful reference points.

Recent seasonal studies exposed a zero-energy movement trap, sensitivity to grazing density and entry date, and the difference between available and reachable forage. The protected travel reserve mitigated deficits under the tested rules, and recovery remains experimental. Continue physiological validation alongside integration.

## Version 0.1 acceptance

From the existing launcher, a user can open a seasonal world, release grazers, observe them moving and feeding, and inspect one animal's condition, intake and energy balance. The user can branch a matched control, apply a drought or vegetation clearance, and compare the outcomes. Saving and reloading restores the plants, animals, clock and random state. Existing plant-only saves still load. Include a documented starter experiment and verify it from a fresh launch.

The user accepted Version 0.1 on 23 December 2026 after walking the app.

The review estimated 65–75% completion and 7–12 focused development sessions for this release. These are planning estimates from the review. The largest uncertainty is integration and verification of animal controls and diagnostics.

| Phase | Work and completion check | Initial estimate |
|---|---|---:|
| 3E | Shared simulation state, paired checkpoints, common update sequence, rough performance measurements and documented engine boundary | 2–4 sessions |
| 3F | Add release controls and render grazers on both ecosystem maps | 3–5 sessions |
| 3G | Select an individual, display latest feeding and energy and add a short history. Verify the complete release workflow | 2–3 sessions |
| 3H | Model mortality and reproduction with explicit accounting. Later notes treat this as an experimental lifecycle and leave seasonal self-regulation open | 3–5 sessions |
| 3I | Profile representative larger worlds and optimise measured bottlenecks | 2–4 sessions |
| 3J | Refine the application and test usability | 2–4 sessions |

Version 0.2 builds toward self-regulation through mortality, reproduction, competing herbivores and predator-prey feedback. Version 1.0 extends the laboratory with configurable species, ecological networks, nutrient cycling, interventions, evolution, larger workloads and scientific calibration. The review estimated 35–45% and 15–25% respectively, with broad uncertainty at those scopes.

## Phase 3E integration

The Ecosystem service owns two instances of the same grazer trial used for headless experiments. The plant world is held within each trial. Branches copy animals and movement state alongside the environment. A versioned pair archive delegates each side to the grazer checkpoint format. A plant-only pair from the old format loads as two empty trials.

The server accepts a release of 1–16 grazers into an empty experiment and exposes their states for rendering. The initial preset uses directed movement and a provisional 10% tissue pool. The frontend release, selection and inspection workflow follows in Phases 3F and 3G.

A local Python 3.12 timing check advanced paired worlds by 30 days and packed the binary response. Median times over three fresh runs were 42, 61 and 120 ms for 12, 24 and 48 cells per side without grazers. With 16 grazers on the active side they were 94, 106 and 189 ms. This measures the local server model and serializer. Browser rendering, transport and sustained throughput require separate measurements.

## Phase 3F browser workflow

The Ecosystem view can release grazers and show their locations on both maps.
The browser test releases four into the active world, advances 30 days,
compares vegetation with the ungrazed control, and verifies that restoring the
save and replaying reproduces the marker positions and biomass totals.
Individual feeding and condition inspection remains a Phase 3G acceptance item.

## Phase 3G individual inspection

Select grazers on either map or from a labelled list. The inspector shows
current body mass, tissue condition and short-term energy, with up to 14 days
of condition, intake and maintenance shortfall. The browser check verifies
release, inspection, comparison, save, restore and deterministic replay.

## Phase 3H mortality

[Experimental starvation mortality](landscape/seasonal/Starvation.md) is available as an opt-in at grazer release. Branches and checkpoints preserve death events. Reproduction and maturation followed as later 3H increments.

[Experimental reproduction](landscape/seasonal/Reproduction.md) adds energy-funded births, herd-size histories and checkpoint replay. Juvenile maturation and multigenerational persistence remain open.

[Food-funded maturation](landscape/seasonal/Maturation.md) closes the experimental lifecycle. A replenished forage control produced a second generation. No juveniles matured in the 365-day seasonal sweep. Phase 3I can profile the integrated workload while multiyear calibration remains open.

## Phase 3I performance

[Paired grazer benchmarks](landscape/seasonal/GrazerPerformance.md) measured simulation, snapshots and checkpoints. Checkpoint compression reduced the largest save by 86%. The current scale offers no measured reason for a broad native port.

## Phase 3J usability

The Ecosystem starter path is the first page of the lab guide: release grazers, inspect one animal, compare drought or clearance with the control, then save and restore. The launcher opens a protocol-6 server and skips older local processes. Shared-cell markers fan out so each animal stays selectable, and the inspector names the other grazers in that cell. Starvation and reproduction remain optional experimental rules. The user accepted Version 0.1 on 23 December 2026 after walking the app. Version 0.2 still owns self-regulating populations and multiyear calibration. The first 0.2 check, a [two-year follow-up](landscape/seasonal/Multiyear.md) of the experimental lifecycle, found no surviving herd and no maturation. The [juvenile diagnosis](landscape/seasonal/JuvenileFailure.md) finds dry-season forage collapse and meals beyond the current travel range. A [travel-range sensitivity](landscape/seasonal/TravelRange.md) up to 64 m still leaves every herd extinct, so the 16 m default stays. The [forage recovery diagnosis](landscape/seasonal/ForageRecovery.md) finds that the longer step consumes the remaining maintenance meals. The [dry-season budget](landscape/seasonal/DrySeasonBudget.md) finds no shoot regrowth to offset grazing. The [wet-season budget](landscape/seasonal/WetSeasonBudget.md) finds that four founders on the 96 m landscape eat through the seasonal shoot stock before the dry season. The [founder-count sensitivity](landscape/seasonal/FounderCount.md) finds that one founder still dies in the first dry season. A [one-founder travel check](landscape/seasonal/LoneTravel.md) at 64 m still leaves every lone founder dead before day 425, so the 16 m default stays. The [rain meal recovery check](landscape/seasonal/RainMealRecovery.md) finds that the second-year rains do not restore a reachable meal before the late 192 m founders starve. The [partial rain intake check](landscape/seasonal/PartialRainIntake.md) finds that the best cell within 64 m stays below a maintenance meal. The [shoot-spread check](landscape/seasonal/ShootSpread.md) finds that grazing has cut those peaks below a meal. The [cell-recovery check](landscape/seasonal/CellRecovery.md) finds that those peaks gain about 0.09 kg a day and cross a meal only after death. The [floor-occupancy check](landscape/seasonal/FloorOccupancy.md) finds that the trapped founder stays in a different cell from the one that later holds a meal. The [later-meal range check](landscape/seasonal/LaterMealRange.md) finds that the first grazed meals lie outside 64 m of the trapped cell. The [starvation-duration check](landscape/seasonal/StarvationDuration.md) finds that windows of 7 to 42 days still leave every two-year herd extinct. The [intake-ceiling check](landscape/seasonal/IntakeCeiling.md) finds that ceilings of 5.18, 5.70 and 6.22 kg/day still leave every two-year herd extinct. The [tissue-reserve check](landscape/seasonal/TissueReserve.md) finds that reserves of 5%, 10% and 15% still leave every two-year herd extinct. The [maturation-cost check](landscape/seasonal/MaturationCost.md) finds that costs of 6, 12 and 24 MJ/kg still leave every two-year herd extinct. The [juvenile appetite check](landscape/seasonal/JuvenileAppetite.md) finds that multipliers of 1.0, 1.4 and 1.8 still produce no maturation. Multiplier 1.0 leaves three juveniles alive at day 790. The [appetite-survivor diagnosis](landscape/seasonal/AppetiteSurvivors.md) finds that those three juveniles persist as lone animals, and that the 1.0 ceiling cannot mature a juvenile before day 790. The [appetite follow-up](landscape/seasonal/AppetiteFollow.md) finds that all three die of starvation after day 790, without maturing. The [newborn-scale check](landscape/seasonal/NewbornScale.md) finds that scales of 10%, 20% and 40% still leave every two-year herd extinct. The [growth-cap check](landscape/seasonal/GrowthCap.md) finds that caps of 0.25, 0.5 and 1.0 kg/day still leave every two-year herd extinct. The [residual-biomass check](landscape/seasonal/ResidualBiomass.md) finds that floors of 5, 10 and 20 g/m² still leave every two-year herd extinct. The [residual-juvenile diagnosis](landscape/seasonal/ResidualJuveniles.md) finds that the three 20 g/m² juveniles survive the first dry season as lone animals and then starve in the second dry season. The [shoot-growth check](landscape/seasonal/ShootGrowth.md) finds that half, default and double rates still leave every two-year herd extinct. Double growth produces two maturations and no second-generation birth. The [doubled-growth adult diagnosis](landscape/seasonal/DoubledGrowthAdults.md) finds that those two adults hold breeding condition for only 12 and 10 days, then starve with meals outside 16 m. The [breeding-window check](landscape/seasonal/BreedingWindow.md) finds that windows of 30, 60 and 120 days still leave every two-year herd extinct. The [tissue-energy check](landscape/seasonal/TissueEnergy.md) finds that tissue densities of 13.18, 26.36 and 52.72 MJ/kg and storage efficiencies of 0.35, 0.7 and 1.0 still leave every two-year herd extinct. The [plant-rate check](landscape/seasonal/PlantRates.md) finds that half, default and double water demand, stress loss and reserve allocation still leave every two-year herd extinct. The [field calibration](landscape/seasonal/FieldCalibration.md) finds that the female stocking estimates match the reference grazer, while newborn mass, the growth cap and the Hatfield harvests do not match the retrieved field quantities. The [harvest-recovery check](landscape/seasonal/HarvestRecovery.md) doubles plant growth so the current-rule Hatfield mean matches 94.8 g/m², and every two-year herd still goes extinct. The kept defaults stay.
