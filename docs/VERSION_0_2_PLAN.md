# Version 0.2 · From a grazing experiment to population feedback

Review of commit 4106a49, 30 December 2026. Start with **A** below. Keep the accepted 0.1 app and published scenarios reproducible. This is a proposed release contract for Cursor, subject to review at each milestone.

**Current milestone · 30 December 2026** — A is implemented and waiting for independent review. See [Milestone A](landscape/seasonal/MilestoneA.md) and the [handoff](landscape/seasonal/MilestoneAHandoff.md). Do not start B until that review.

## Where we stand

The owner accepted 0.1 on 23 December. The paired lab supports plants, grazing, optional starvation, births, maturation, inspection and replay. The [two-year census](landscape/seasonal/Multiyear.md) and subsequent sensitivity work establish repeatable collapse in the tested closed patches. Even the [harvest comparison](landscape/seasonal/HarvestRecovery.md) ends with zero survivors in 96 runs. The new results narrow the questions. They do not establish that a wildebeest population should persist on a patch this small.

The original [release plan](FIRST_RELEASE_PLAN.md) includes competing herbivores and predator feedback. The newer status notes emphasize one-herd persistence. Use **0.2a** for that intermediate review and retain both interactions in the full 0.2 scope. Do not release on the strength of a single surviving herd.

## Findings that change the next task

1. **The meal definition can hide opportunities.** In landscape/grazing.py, GrazingTrial.run calls move once and feed once each day. Wider searches still select one cell. I replayed the 24 four-founder control runs through day 425 or extinction (six weather seeds, two placement seeds, two widths, baseline growth, reproduction off, mortality on). Among animal-days with positive dawn energy and no affordable single cell meeting maintenance plus walking cost, an affordable two-stop path could cover that demand on **744/3,659 (20.3%)** at 96 m and **978/7,613 (12.8%)** at 192 m. Reproduce with `python3 -m landscape.meal_access_review`. The diagnostic keeps the 16 m total route, current intake request, stubble and dawn travel budget. It assumes perfect knowledge and uncontested food along the original trajectories. Several animals may count the same food. These are opportunities, not predicted survival gains. Most missed meals still fail this screen.
2. **Calculate the scale before tuning biology.** Four reference adults require about 6,455 kg dry matter per year at 4.4215 kg/day each, before additional travel and reproduction. The two footprints are 0.9216 and 3.6864 hectares. Their implied edible demand is about 7,005 and 1,751 kg/ha/year. Compare with sustainable edible production and seasonal carryover. Summing daily standing biomass counts the same food repeatedly. Four founders on the two sizes also change density fourfold. The regenerated valley changes slope and soil pattern.
3. **The calibration changes models.** landscape/harvest_recovery.py fits Rules in the Hatfield Catchment, then transfers a multiplier to Integrated and landscape/density.py. The growth equations and harvest contexts differ. The mean at 2× is close, while 1.75× has lower mean absolute error. Treat the multiplier as sensitivity evidence. The calibration report lists 37 kg at birth, which is reference size. The default actual newborn mass in Grazer.mass_kg is 34.225 kg after subtracting tissue deficit. Compare like quantities and correct that label in the next report.
4. **The reproductive budget is incomplete.** apply_births transfers about 34.39 MJ into liquid and tissue stores. A new animal also acquires structural mass without a developmental debit. Every qualifying adult can repeat this after 60 healthy days. The 64-animal ceiling can suppress births and order can decide which adults breed. Document the ceiling and count suppressed events. A plateau against that ceiling cannot demonstrate regulation.
5. **A lab run can differ from a published run before release.** EcosystemLab.reset warms up with dispersal off and enables it afterwards. The lifecycle trials enable it from initialization, enter on day 60 and use different placement and decision seeds. The UI offers 0, 120 and 365. A shared named preset would make claims reproducible from the app. Preserve older saves and existing preset semantics.

## Research implications

Wilmshurst and colleagues observed scale-dependent habitat choice and the importance of greenness. Model encounters, travel and feeding opportunities at distinct scales. A short step can represent a feeding bout. The paper does not prescribe a particular count of bouts. [USGS study](https://pubs.usgs.gov/publication/70021647)

Mduma, Sinclair and Hilborn linked mortality to dry-season food availability in relation to population density over a long observation record. Record dry-season edible food per animal, recruitment and losses separately. Their regional population cannot set a survival target for this closed patch. [Food regulates the Serengeti wildebeest](https://besjournals.onlinelibrary.wiley.com/doi/10.1046/j.1365-2656.1999.00352.x)

## Cursor implementation order

### A · Reproduce and diagnose before changing defaults

- Extract one versioned scenario constructor used by the CLI and a new lab preset. Include weather, terrain, founder and decision seeds, entry day, dispersal during warm-up, physical cell area, rules and units. Record configuration with each result. Reproduce the baseline census and compare maps, agents and RNG continuation across a save, a branch and a lab replay. Add an exact 0.1 regression fixture.
- Record one daily ledger per run for edible stock above stubble at dawn, actual removals, next-dawn stock, plant growth, allocation, senescence and threshold crossings. Distinguish net stock change from gross production. Check closure numerically. Track demand by age, reserve change, animal-days at zero movement energy, and deaths before the next rain.
- For a fixed adult demand schedule, compare a global optimistic allocation of available edible stock, local single-cell potential, two-stop potential, and realized intake. Use a shared stock ledger for allocation. An ungrazed trajectory is a reference because grazing can change later production. Test a contrived two-cell meal, shared-cell conflict, empty reserve, and a distant rich patch.
- **Review gate** — supply a small matrix of failure causes by season and density plus one replayable example. Where edible production cannot cover fixed demand, prioritize area, seasonal forage and stocking scenarios. Where accessible food is missed, proceed to B. Keep the harsh small patch as a negative control.

### B · Test two feeding opportunities with the original budget

Implement a selectable one- or two-bout policy. Start with the same 16 m daily path, independent of sight radius. Charge actual path length. Bound the sum of both meals by one daily physiological allowance. Ration simultaneous claims fairly in each bout. Pay maintenance once, update tissue, reproduction, death and plants once, and preserve one history row per animal-day. Make the second decision on remaining shoots. Keep the original zero-energy rule and cross the policy with the existing travel buffer on/off. Include deterministic tie-breaking and replay tests. Run baseline and new policies with identical seed blocks. If benefit is small, publish the null result and keep the simpler default.

### C · Establish a defensible resource regime and lifecycle

- Run a small factorial design crossing grazing density, area and seasonal carryover. Include a low-density larger landscape, equal-density pairs, ungrazed and replenished controls. Test a measured standing-dry pool separately if data support it. Define edible fraction, energy, decay, trampling and litter transfers before implementation. Avoid converting all litter to food. Use the actual density engine for harvest comparisons, with held-out years or treatments and seasonal errors.
- Resolve birth accounting with an explicit reproductive investment pool or a documented external subsidy. Track offspring reference and live mass separately. Record parent costs, failed investment, growth and maturation, death/export and any returned biomass. Add a minimum interbirth interval independent of the healthy-condition streak. Keep assumptions labeled until validated. Test energy and mass closure over a full generation.
- **0.2a review** — predeclare a small holdout suite of new weather and terrain seeds before selecting parameters. Follow at least five annual cycles and extend through two potential offspring breeding windows. Report extinction time, cohort survival, second-generation births, per-capita recruitment and mortality, end-of-dry-season biomass, peak and minimum counts and ceiling hits. Show repeated recruitment in a plausible positive regime and collapse in a resource-poor control. Compare per-capita net growth from low and high starting densities under matched weather. Test recovery after a removal against a paired control. Report variation by independent weather block. Survival alone is insufficient. If unsupported, keep the scenario experimental and investigate the failed mechanism.

### D · Complete the original 0.2 scope

1. Add two data-defined herbivore types using a shared scheduler. Preserve identity through births, deaths and saves. Verify identical-type label swaps, shared resource debits, and single-type removal. Compare competition with each species alone. Allow competitive exclusion as an outcome.
2. Add one optional predator policy after prey recruitment works. Track encounters, attacks, kills, prey removal, consumed mass and residual carcass/export. Test zero prey, isolated animals, simultaneous attacks and prey-density response. Compare predator presence, absence and removal from a common checkpoint.
3. Expose the accepted presets, seed and area, species counts, event histories and resource diagnostics in Ecosystem. Verify Chrome release, intervention, branching, save, restart and exact replay. Re-run Python, frontend build, browser checks and performance workloads. Record the actual commit and reproducible commands. Keep version tagging and publishing as explicit release decisions.

## How to hand work back

For each gate, send the commit, diff summary, test commands and results, comparison table, assumptions, counterexamples and one decision requiring review. Keep the narrative in short linked reports. Update the current milestone here and avoid appending the entire research history to every earlier report. Next Cursor task is A only.
