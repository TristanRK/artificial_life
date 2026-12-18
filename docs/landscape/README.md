# Phase 0B · The living landscape

**Question.** On flat, uniform ground, can plant-dependent infiltration and
surface water movement amplify tiny biomass differences into persistent patches?

Start with a theoretical reference system whose equilibrium and early spatial
response can be calculated independently. The [experiment plan](EXPERIMENTS.md)
sets out predictions and failure conditions. No ecosystem trajectories have
been simulated in this phase.

## Why these mechanisms

[Rietkerk et al. (2002), pp. 525–528](https://pure.knaw.nl/ws/files/478890/Rietkerk_ea_3482.pdf)
link vegetation-dependent infiltration to the redistribution of surface water.
A patch that infiltrates faster draws water from nearby bare ground, while
plants deplete the water they use. This permits local growth and competition
at a distance without assigning patch locations. Their flat terrain model,
parameter set and Figure 2 domain and duration anchor this reference case.
The controls, initialisation, discretisation and diagnostics below are our choices.

[Klausmeier (1999)](https://doi.org/10.1126/science.284.5421.1826)
and [work on slope and hysteresis](https://pmc.ncbi.nlm.nih.gov/articles/PMC4233725/)
motivate a later directional-flow variant. Keep slope zero here so orientation
cannot be attributed to downhill transport. Diffusion represents effective
redistribution. It does not resolve individual flow channels.

## Model contract

Use a flat 400 m square with 200 × 200 equal cells, 2 m spacing and periodic
edges on both axes. Coordinates are cell centres. Store three double-precision
fields. O is surface water depth in mm, W is effective root-zone water in mm
and P is live plant biomass density in g/m², representing one grass functional
group. Divide P by 1000 for kg/m² displays. W is neither volumetric moisture
nor a measured soil profile. Time is in days. All rates below are per day.

Define infiltration I, root uptake U and combined soil evaporation and drainage L
in mm/day. R is spatially uniform rainfall in mm/day.

~~~text
a(P) = α (P + k₂ f) / (P + k₂)
I = a(P) O
U = g P W / (W + k₁)
L = r W

∂O/∂t = R − I         + Dₒ ∇²O
∂W/∂t = I − U − L     + D𝑤 ∇²W
∂P/∂t = c U − d P     + Dₚ ∇²P
~~~

Plant diffusion approximates local spread. Biomass lost to mortality leaves
the live pool. There is no spontaneous recruitment from a completely bare world.
U exits the water budget as plant use. The coefficient c relates water use to
biomass production. Carbon fixation and respiration are implicit. No closed
carbon, nutrient or energy budget is claimed.

| Quantity | Reference value | Interpretation |
|---|---:|---|
| α | 0.2 /day | limiting infiltration rate coefficient |
| f | 0.2 | bare-ground fraction of α |
| k₂ | 5 g/m² | half of infiltration enhancement |
| g | 0.05 mm m²/(g day) | maximal uptake per biomass |
| k₁ | 5 mm | half-saturation of uptake |
| c | 10 g/(m² mm) | conversion per water depth used |
| r | 0.2 /day | combined soil water loss coefficient |
| d | 0.25 /day | reference mortality coefficient |
| Dₒ, D𝑤, Dₚ | 100, 0.1, 0.1 m²/day | surface, soil and plant redistribution |
| R | 1.10 mm/day | chosen constant forcing, 401.5 mm per 365 days |

Use these literature model values as a mathematical benchmark. In particular,
the fast mortality and unbounded soil store require reassessment before
interpreting seasonal survival. The chosen rain lies within the one-dimensional
instability interval in Rietkerk Figure 3. Our two-dimensional check is separate.

## Numerical contract for Phase 1

1. Use a synchronous forward Euler reference step. Read an immutable old
   state and write a second buffer. For each field X, use the four cardinal
   neighbours with wrapped indices and Laplacian (sum of neighbours − 4X)/h².
   Compute each local transfer once and reuse it in both affected fields.
2. At 2 m use 128 equal substeps per day. The surface diffusion limit alone
   is h²/(4Dₒ) = 0.01 day. A daily explicit step would be unstable.
   At 1 m use 512 substeps. Keep reporting and rainfall boundaries on whole days.
3. Require nonnegative inputs and positive half-saturation constants. For
   nonnegative parameters with f ≤ 1, require Δt times each of the following
   bounds to be ≤ 0.9 before advancing. Use the actual fixed coefficient
   when feedback is disabled.

~~~text
4 Dₒ/h² + α
4 D𝑤/h² + r + g max(P)/(k₁ + min(W))
4 Dₚ/h² + d
~~~

These sufficient bounds keep the old-cell contribution nonnegative. If needed
bisect the step recursively and recompute the bounds after each accepted
half. Fail with state diagnostics for nonfinite inputs, negative outputs or
more than 20 bisection levels. Never silently clamp. Accuracy still requires
refinement tests. A faster integrator must pass the reference tests first.

4. At each accepted step check the following domain-mean balances. Use
   deterministic reductions. Multiplying summed depths by cell area in m²
   gives litres, and summed biomass densities by area gives grams.

~~~text
Δmean(O + W) = Δt mean(R − U − L)
Δmean(P)     = Δt mean(c U − d P)
~~~

Log integrated rain, infiltration, uptake, soil loss, growth, mortality and
residuals daily. Internal redistribution and infiltration must cancel globally.
Include stores, time, forcing schedule, parameters, cumulative fluxes, random
state and model revision in checkpoint metadata. Save at whole-day boundaries.

## Southern African extension

[A Kruger rainfall manipulation study](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0175402)
motivates separating event intensity from annual total and observing shallow
and deep water. [Kruger nitrogen research](https://pmc.ncbi.nlm.nih.gov/articles/PMC4571688/)
motivates measuring mineralisation by season and vegetation cover. Neither
study calibrates this reference model.

After verification, use a synthetic 365-day year beginning 1 October. Compare
500 mm/year as 50 × 10 mm or 25 × 20 mm. Place event j on zero-based day
floor(180 j/N), j = 0…N−1, as a constant rate over that day. Repeat for
ten years, branch and remove two wet seasons, then restore for five years.
This schedule is a proposed stress test. Check seasonal persistence before
using it for recovery claims. Record collapse even if it happens in controls.

For regional work select a site and obtain daily weather, profile depths,
soil hydraulic measurements, seasonal live biomass and independent validation
years. Add finite shallow and deep stores, percolation, overflow, separate
evaporation and drainage, and grass dormancy before drawing field conclusions.
Use measured retention and conductivity for soil classes. Introduce temperature
via weather-driven evaporative demand. Track litter and mineral nitrogen in
g N/m² with plant uptake, mortality return, mineralisation and leaching before
allowing nutrient limitation. Keep these mechanisms disabled in the reference
experiment so prescribed heterogeneity cannot explain emergent patterns.
