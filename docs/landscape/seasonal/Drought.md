# 2C.5t · Drought duration and recovery

![Controlled water challenges and recovery](stress_recovery.png)

## Prescribed water supply

Start with the usual two vegetation groups. Give them 14 fully supplied days, then 0, 1, 3, 7, 14, 28 or 56 restricted days, then 28 fully supplied days. A separate run interrupts 14 restricted days with a seven-day wet interval. Use 4 mm/day atmospheric demand. Expose roots and soil evaporation to 8 mm per zone on wet days and 0.5 mm upper plus 0.25 mm lower on restricted days. Reset these amounts daily. These are accessible stores in a physiological challenge, not rainfall inputs. Unused water does not carry over. [Daily trajectories](drought_daily.csv) and [scores](drought_scores.csv) report simulated values.

| Mechanism | Shoots after 14 dry days | Days to recover | Shoots after 56 dry days | Days to recover |
|---|---:|---:|---:|---:|
| Immediate control | 45.3 | 17 | 19.3 | >28 |
| Half stress loss | 58.1 | 10 | 31.6 | 24 |
| Demand regulation | 47.0 | 17 | 22.1 | >28 |
| Continuous memory | 57.6 | 10 | 25.2 | 27 |
| Delayed loss | 65.3 | 6 | 30.0 | 23 |
| Regulation + delayed loss | 67.1 | 7 | 37.5 | 19 |
| Both + reserve expenditure | 70.9 | 5 | 47.9 | 16 |

Shoot mass is g/m². Recovery means first return to the pre-stress 77.93 g/m². It does not measure convergence with continuously watered plants. Blank recovery cells in the CSV indicate no return during follow-up.

After equal time and water supply compare 14 dry then 7 wet days with 7 dry, 7 wet then 7 dry days. The immediate control ends at 58.0 versus 55.1 g/m², delayed loss at 80.1 versus 86.1. The last day differs in water status. This comparison shows sensitivity to sequence, including the timing of regrowth. All modes used 3.5 mm of root water during the 14 consecutive restricted days. The supply ceiling prevented this challenge from establishing water savings through demand regulation.

## Hypotheses

Each run owns its state. Update group-specific memory M toward today's unmet fraction U using M = U + (M_previous − U) exp(−1/τ). Use τ = 7 days during accumulation and 2 during recovery. Zero demand gives zero unmet fraction in the experimental responses. Memory starts at zero and persists between seasonal cuts. This is a daily diagnostic.

- The immediate rule loses 0.8% of shoots daily plus 4.5% times U. Half rate changes only the latter coefficient to 2.25%.
- Demand regulation multiplies root requests by 1 − 0.6 M_previous. It approximates closure without measuring stomatal conductance. The unmet fraction uses the reduced request. Unused atmospheric demand is not reassigned.
- Continuous memory scales stress loss by M. Delayed loss scales it by max(0, (M − 0.4)/0.6). Neither incurs additional stress loss once requests are met. Lost tissue remains litter.
- Reserve support adds to the combined treatment. Spend up to one unit of reserves per unit of shoot loss avoided, protecting at most half of the stress loss. Reserve costs follow regrowth and maintenance and count in respiration. The 56-day challenge costs 25.8 g/m² of reserves. This tests a trade-off in tissue retention. It does not establish a survival advantage under repeated drought.

All response rates, thresholds and costs are illustrative. The experiment checks plant mass daily. Application defaults are unchanged.

## Field comparisons

Reuse [Hatfield's daily weather and harvest protocol](Turnover.md) with 64 histories per treatment, 448 in total. The control reproduces all earlier native daily-weather summaries. Values are mean absolute errors in g/m² per harvest and percentage points for relative loss. [All Hatfield comparisons](drought_hatfield.csv).

| Treatment | Overall | Spring | Summer | Relative loss |
|---|---:|---:|---:|---:|
| Control | 64.22 | 24.17 | 104.28 | 25.12 |
| Half rate | 57.63 | 25.74 | 89.53 | 22.96 |
| Demand regulation | 58.58 | 22.08 | 95.08 | 28.58 |
| Continuous memory | 60.18 | 27.68 | 92.68 | 24.26 |
| Delayed loss | 57.77 | 30.72 | 84.81 | 24.20 |
| Combined | 57.56 | 32.20 | 82.91 | 27.69 |
| Combined + reserves | 55.06 | 31.88 | 78.23 | 26.07 |

The reserve treatment gives the smallest overall error, but worsens spring and relative drought response compared with control. Delayed loss scarcely differs from simply halving the rate overall. Demand regulation alone improves both seasonal harvest errors at the expense of relative drought response.

The [Stillwater replays](drought_stillwater.csv) use the same 2020 and shortened 2024 periods as [before](SiteValidation.md). Demand regulation alone reduces uptake from 319.2 to 312.5 and 204.3 to 199.4 mm. Combined treatment with reserve spending increases it to 330.2 and 217.5 mm. Deep moisture MAE changes from 13.51 to 13.37 points in 2020 and 9.73 to 9.75 in 2024 with reserve support. The large simulated differences in shoot retention did little to resolve deep drying.

These are reused data. Neither site measures individual stress memory or reserve costs. Keep the control. Test repeated pulses and reserve exhaustion against the simpler half-rate alternative, then seek independent recovery observations.

## Reproduce

Run from the repository root with existing weather files.

```sh
python3 -m landscape.stress_recovery
python3 -m landscape.drought_field
python3 -m landscape.stress_plot
python3 -m unittest discover -s tests
```
