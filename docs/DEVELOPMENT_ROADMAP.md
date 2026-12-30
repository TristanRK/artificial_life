# Development roadmap

**Current work · 30 December 2026** — [Version 0.2 review and implementation plan](VERSION_0_2_PLAN.md). Start at A, scenario parity and forage accounting.

| Phase | Exit condition |
| --- | --- |
| 0A · Technology | Comparable workloads pass and engine choice is recorded |
| 0B · Scientific specification | Agree on units, equations, parameters, boundaries and reference experiments |
| 1 · Simulation engine | Headless runs, replay and identical checkpoint branches pass tests |
| 2 · Living landscape | Water budgets close and feedback experiments are reproducible |
| 3 · Herbivores | Grazing, mortality and reproduction account for biomass and energy |
| 4 · Predators | Measure consumption across densities and compare functional responses |
| 5 · Communities | Record potential, encounter and realised networks across species |
| 6 · Experiments | Compare drought, removal and restoration against paired controls |
| 7 · Evolution | Verify heritability, variation, selection and trade-offs |
| 8 · Open-ended artificial life | Test whether roles emerge under relaxed constraints |

Keep simpler mechanisms selectable as controls. Each phase adds validation tests.

## Route out of Phase 2C · 22 December 2026

1. **2C.6e — Spatial representation.** Compare continuous plant densities,
   cell-bound demography and independently sized plant territories on the same
   area. Separate water-map averaging from changing the biological unit. Finish
   with a representation decision, known limits and a control for integration.
2. **2D — Integrated landscape.** Couple plant demand and uptake to seasonal
   terrain and soil water. Add growth, dormancy, local recolonisation and litter
   accounting. Verify budgets, matched control branches and checkpoint replay.
   Expose the paired drought experiment in the lab and profile it before porting
   bottlenecks. Preserve the current application as a reference.
3. **3 — Grazers.** Start with one mobile consumer. Record potential feeding,
   encounters, actual consumption and energy balance. Compare ungrazed and grazed
   branches before adding predators. Revisit nutrient recycling once litter and
   consumption flows can be reconciled.

Field validation continues alongside integration. Keep detailed bud biology
optional unless it materially changes an experiment's interpretation.

## First release integration

[Architecture review and first release plan](FIRST_RELEASE_PLAN.md) defines Version 0.1 and the Phase 3E–3J sequence. The user accepted Version 0.1 on 23 December 2026 after walking the app. Version 0.2 continues with self-regulating populations and multiyear calibration.
