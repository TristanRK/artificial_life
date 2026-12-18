# Experiment L01 · Do small differences grow?

Read the [model contract](README.md) first. These tests distinguish numerical
errors, amplification of a particular wavelength and long-term pattern formation.

## Independent prediction

Without plants the uniform equilibrium has W = R/r and O = R/a(0).
An infinitesimal plant can grow there if c g W/(W+k₁) > d. With the reference
coefficients this changes sign at R = 1 mm/day. This is an invasion threshold,
not a prediction of the rainfall at which existing patches disappear.

At positive uniform equilibrium,

~~~text
W* = d k₁/(c g − d) = 5 mm
P* = c (R − r W*)/d = 4 g/m²
O* = R/a(P*) = 9.9 mm
I* = 1.1, U* = 0.1, L* = 1.0 mm/day
growth = mortality = 1 g/m²/day
~~~

For the controls, freeze a at a(P*) = 1/9 per day when disabling feedback.
Disable only surface transport by setting Dₒ = 0. Keep all else identical.
This preserves the same starting fluxes and equilibrium in all four arms.

Run `python3 docs/landscape/check.py` with NumPy. It evaluates the reaction
Jacobian J in O,W,P order for each arm and subtracts the diagonal diffusivity
matrix multiplied by the positive discrete Laplacian magnitude

~~~text
q = 4 [sin²(π m/N) + sin²(π n/N)] / h²
~~~

for each distinct absolute mode pair m,n on an N × N grid. The largest real
part of the resulting eigenvalues gives the initial continuous-time growth
rate on that grid. The results below were calculated for both 2 m and 1 m.

| Feedback | Surface transport | Uniform rate /day | Fastest rate /day |
|---|---|---:|---:|
| on | on | −0.028380 | +0.026401 |
| on | off | −0.028380 | −0.028380 |
| off | on | −0.012669 | −0.012669 |
| off | off | −0.012669 | −0.012669 |

Only the full system amplifies a spatial mode. One fastest mode is (5,7)
with wavelength 400/√74 ≈ 46.5 m and doubling time ≈ 26.3 days. Symmetric
orientations tie. This predicts early behaviour near equilibrium. Nonlinear
dynamics can change the dominant scale or eliminate the pattern.

## Verification gates

- Uniform equilibrium over 30 days must stay within 1e−10 absolute per field.
  With P initially zero everywhere it must remain zero. With no rain and no
  initial water, biomass decays by the explicit mortality factor each step.
- Transfer-only fixtures must conserve the corresponding sums. A unit surface
  impulse at a corner with reactions and rain off puts 0.1953125 in each
  wrapped cardinal neighbour and 0.21875 at the source after one 2 m step.
- Per-step mean balance residuals must be below 1e−10 in field units and
  cumulative residual below 1e−8 times max(1, initial mean store plus integrated
  positive inputs). Reject negative or nonfinite states.
- Perturb P alone by 0.0004 cos(2π(5x+7y)/400) at cell centres, keeping O,W
  uniform. Fit log absolute Fourier amplitude over days 40–100. Require the
  full model slope within 2% of log(1+0.026401 Δt)/Δt. Repeat with half Δt
  and at 1 m. Investigate any failed tolerance before interpreting trajectories.
- A day-30 checkpoint resumed to day 100 must match an uninterrupted run
  bitwise on the same build and hardware. Rendering must leave state unchanged.

## Paired nonlinear trial

1. Pilot seed 0 for 365 days and measure runtime. Then run seeds 0–9 in
   every arm for 3000 days. Use NumPy PCG64, row-major independent uniform
   draws on [−1,1), subtract the sample mean and multiply by 0.04 g/m².
   Add to P* only. Save the initial fields and reuse across each quartet.
2. Record daily means, extrema, balance errors and spatial standard deviation
   of P. Save fields every 100 days and at day 365. Compute radial power of
   mean-centred P by summing squared Fourier amplitudes in integer radial
   bins rounded to nearest mode, excluding zero. Report spacing 400/bin in
   metres and power fraction in bins 7–10. Mark spacing undefined when
   standard deviation falls below 1e−10. Inspect maps for grid alignment.
3. Primary contrast is the paired difference in biomass spatial standard
   deviation at day 365 between the full system and each control. Report all
   seeds and median differences. Test joint action with the interaction
   contrast SD(on,on) − SD(on,off) − SD(off,on) + SD(off,off).
   Repeat summaries over the final 300 days to assess persistence. A positive
   early contrast alone does not establish persistence or hysteresis.
4. Repeat the pilot with half Δt and 1 m cells, copying each original
   perturbation into its four children. Compare the contrast sign, dominant
   scale and budgets. Flag a change above 10% in dominant spacing or mean
   biomass for investigation. This is a proposed numerical screen. Repeat
   with a larger domain to check finite-size effects before generalising.
