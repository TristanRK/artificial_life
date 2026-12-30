# Living landscape · Phase 1

[Open the standalone pilot](../docs/landscape/Pilot.html) in a browser.
The nine snapshots use a common scale per layer. Their colour values are
quantised for display. Use checkpoints for quantitative work.

From the repository root on macOS with make, a C++17 compiler and Python
3.12 with NumPy (tested with 2.1.2), run these commands. This project does
not need Streamlit or TensorFlow. Rebuild after changing the C++ source.

~~~sh
make -C landscape
python3 -m unittest discover -s tests -v
python3 -m landscape.verify
pilot=$(mktemp -d)
python3 -m landscape.pilot "$pilot"
python3 -m landscape.view "$pilot" "$pilot/Pilot.html"
echo "$pilot"
~~~

The temporary directory holds full precision checkpoints, daily records
and the exported viewer. Use a persistent directory to keep a new run.
The pilot writes fixed filenames and replaces prior snapshots there.

## Python experiments

~~~python
from landscape import World

world = World(seed=0).run(100)
world.save("day100.npz")
control = world.branch()
dry = World.load("day100.npz")
dry.schedule.update({day: 0. for day in range(100,130)})
for branch in (control,dry):
    branch.run(90)
    print(branch.day, branch.history[-1])
~~~

A day is the number of completed simulation days. Schedule keys are
zero-based integers. Each entry overrides rainfall in mm/day for one
day. Absent dates use the configured rate. A branch copies history, state,
schedule and PCG64 state. Use branch(feedback=False) or branch(surface=0)
for L01 controls. Geometry is fixed within a branch. Config defaults and
initial values follow the [contract](../docs/landscape/README.md).
Changing rates does not recalculate equilibrium. Pass fields explicitly
for other initial states. Treat world.fields as read-only once started.

The C++ stepper advances a full day per Python call, in double precision
on one CPU thread. Independent pilot worlds use separate threads.
World.fields has shape (3,n,n) in O,W,P order. Daily records include
means, extrema, biomass spatial SD, accepted substeps, integrated fluxes
per unit area, maximum absolute step residuals and signed cumulative
residuals. Save files include the algorithm revision. Use the same build
and hardware for exact replay. Only the flat periodic model is implemented.

## Headless seasonal plant and water exchange

See [Phase 2D.1](../docs/landscape/seasonal/Integrated.md) for the opt-in
continuous plant model, checkpoint example and paired rain exclusion results.

[Phase 2D.2](../docs/landscape/seasonal/SeasonalCompetition.md) adds an
opt-in mixed stand, per-strategy water and mass records and recovery controls.

[Phase 2D.3](../docs/landscape/seasonal/Recolonisation.md) adds optional paid runners, seeds and arrival barriers for headless recovery experiments.

[Phase 3A](../docs/landscape/seasonal/Grazing.md) introduces stationary grazers, dry matter and energy ledgers, and checkpoint replay on the 12 × 12 reference.

[Phase 3B](../docs/landscape/seasonal/Foraging.md) adds autonomous movement, local perception and energy costs to the headless grazer trials.

[Phase 3C](../docs/landscape/seasonal/Hunger.md) compares hunger, rest, selective feeding and protected travel energy in headless trials.

[Phase 3D.1](../docs/landscape/seasonal/Condition.md) adds optional tissue reserves and controlled restriction and refeeding trials.

[Phase 3D.2–3D.4](../docs/landscape/seasonal/Recovery.md) measure recovery sensitivity, seasonal forage, entry dates and landscape size.

[Annual grazing](../docs/landscape/seasonal/AnnualGrazing.md) follows full-reserve herds through depletion, returning rains and a protected travel balance.

[Phase 3E](../docs/FIRST_RELEASE_PLAN.md) integrates grazer trials into the paired Ecosystem lab.

[Phase 3F–3G](../docs/landscape/seasonal/EcosystemLab.md) add release controls, map markers and individual inspection.

[Phase 3H](../docs/landscape/seasonal/Starvation.md) adds optional starvation, reproduction and maturation. Seasonal herds remain experimental.

[Phase 3I](../docs/landscape/seasonal/GrazerPerformance.md) profiles paired grazer workloads and checkpoint size.

[Phase 3J](../docs/landscape/seasonal/EcosystemLab.md) is the starter path for release, inspection, drought or clearance, and save-restore.

[Version 0.2](../docs/landscape/seasonal/Multiyear.md) follows the experimental lifecycle for a second year. Seasonal herds still collapse.

[Juvenile diagnosis](../docs/landscape/seasonal/JuvenileFailure.md) traces that collapse to dry-season forage access.

[Travel-range sensitivity](../docs/landscape/seasonal/TravelRange.md) finds that steps up to 64 m still leave every two-year herd extinct.

[Forage recovery](../docs/landscape/seasonal/ForageRecovery.md) finds that the longer step strips maintenance meals from the landscape.

[Dry-season budget](../docs/landscape/seasonal/DrySeasonBudget.md) finds no shoot regrowth to offset grazing. Herds still die while ungrazed controls hold meals.

[Wet-season budget](../docs/landscape/seasonal/WetSeasonBudget.md) finds that four founders on the 96 m landscape eat through the seasonal shoot stock before the dry season.

[Founder-count sensitivity](../docs/landscape/seasonal/FounderCount.md) finds that one founder survives the wet season and still dies in the first dry season.

[One-founder travel](../docs/landscape/seasonal/LoneTravel.md) finds that a 64 m step still leaves every lone founder dead before day 425.

[Rain meal recovery](../docs/landscape/seasonal/RainMealRecovery.md) finds that the second-year rains do not restore a reachable meal before the late 192 m founders starve.

[Partial rain intake](../docs/landscape/seasonal/PartialRainIntake.md) finds that the best cell within 64 m stays below a maintenance meal while the late founders can still move.

[Shoot spread](../docs/landscape/seasonal/ShootSpread.md) finds that grazing has cut recovering peaks below a meal, while the ungrazed landscape still holds meal-sized cells.

[Cell recovery](../docs/landscape/seasonal/CellRecovery.md) finds that the richest depleted cell gains about 0.09 kg a day and crosses a meal only after the founders die.

[Floor occupancy](../docs/landscape/seasonal/FloorOccupancy.md) finds that after the tissue floor the founder stays in a different cell from the one that later holds a meal.

[Later meal range](../docs/landscape/seasonal/LaterMealRange.md) finds that the first grazed meals lie outside 64 m of the trapped cell, and that meals enter 16 m only after death.

[Starvation duration](../docs/landscape/seasonal/StarvationDuration.md) finds that windows of 7 to 42 days still leave every two-year herd extinct.

[Intake ceiling](../docs/landscape/seasonal/IntakeCeiling.md) finds that ceilings of 5.18, 5.70 and 6.22 kg/day still leave every two-year herd extinct.

[Tissue reserve](../docs/landscape/seasonal/TissueReserve.md) finds that reserves of 5%, 10% and 15% still leave every two-year herd extinct.

[Maturation cost](../docs/landscape/seasonal/MaturationCost.md) finds that costs of 6, 12 and 24 MJ/kg still leave every two-year herd extinct.

[Juvenile appetite](../docs/landscape/seasonal/JuvenileAppetite.md) finds that multipliers of 1.0, 1.4 and 1.8 still produce no maturation. Multiplier 1.0 leaves three juveniles alive at day 790.

[Appetite survivors](../docs/landscape/seasonal/AppetiteSurvivors.md) finds that those three juveniles persist as lone animals, and that the 1.0 ceiling cannot mature a juvenile before day 790.

[Appetite follow-up](../docs/landscape/seasonal/AppetiteFollow.md) finds that all three 1.0 survivors die of starvation after day 790, without maturing.

[Newborn scale](../docs/landscape/seasonal/NewbornScale.md) finds that scales of 10%, 20% and 40% still leave every two-year herd extinct.

[Growth cap](../docs/landscape/seasonal/GrowthCap.md) finds that caps of 0.25, 0.5 and 1.0 kg/day still leave every two-year herd extinct.

[Residual biomass](../docs/landscape/seasonal/ResidualBiomass.md) finds that floors of 5, 10 and 20 g/m² still leave every two-year herd extinct.

[Residual juveniles](../docs/landscape/seasonal/ResidualJuveniles.md) finds that the three 20 g/m² juveniles survive the first dry season as lone animals and then starve in the second dry season.

[Shoot growth](../docs/landscape/seasonal/ShootGrowth.md) finds that half, default and double rates still leave every two-year herd extinct. Double growth produces two maturations and no second-generation birth.

[Doubled-growth adults](../docs/landscape/seasonal/DoubledGrowthAdults.md) finds that those two adults hold breeding condition for only 12 and 10 days, then starve with meals outside 16 m.

[Breeding window](../docs/landscape/seasonal/BreedingWindow.md) finds that windows of 30, 60 and 120 days still leave every two-year herd extinct.

[Tissue energy](../docs/landscape/seasonal/TissueEnergy.md) finds that tissue densities of 13.18, 26.36 and 52.72 MJ/kg and storage efficiencies of 0.35, 0.7 and 1.0 still leave every two-year herd extinct.

[Plant rates](../docs/landscape/seasonal/PlantRates.md) finds that half, default and double water demand, stress loss and reserve allocation still leave every two-year herd extinct.

[Field calibration](../docs/landscape/seasonal/FieldCalibration.md) finds that the female stocking estimates match the reference grazer, while newborn mass, the growth cap and the Hatfield harvests do not match the retrieved field quantities.

[Harvest recovery](../docs/landscape/seasonal/HarvestRecovery.md) finds that doubling plant growth matches the Hatfield harvest mean and still leaves every two-year herd extinct.
