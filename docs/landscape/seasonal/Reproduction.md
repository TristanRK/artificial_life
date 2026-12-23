# Phase 3H · Experimental reproduction

In the Ecosystem lab, enable **Experimental reproduction** before release. The birth log names each offspring and parent, and herd-size history shows up to 14 recent observations on each side. The rule works alongside optional starvation mortality. To see births, create a 24 × 24 pair at day 120 with weather seed zero, release four grazers and advance 60 days.

An adult must finish 60 consecutive days with at least 90% of its tissue pool, 75% of its liquid energy capacity and no unpaid maintenance. It can then pay for a birth from its liquid reserve. For the default grazer, 34.388 MJ is debited and transferred to the offspring's short-term and tissue stores. A birth resets the parent's streak. The feeding history records the daily feeding outcome before the birth transfer, and the current state reflects the debit.

The offspring begins at 20% of adult reference size, with scaled maintenance and capacity, half of its short-term store and a quarter of its tissue store. It feeds, moves and can die under the same rules. Juveniles stay at that size and cannot breed. The energy transfer accounts for the two tracked reserves. Structural body mass is introduced at birth without a model of gestation or structural biomass conversion. The model uses a 64-live-grazer ceiling. Parameters are exploratory and require maturation and further validation before studying multigenerational persistence.

## Experiments

The forage-rich control replenishes a stationary grazer's cell each day. A birth occurs on day 60 and the test verifies that the parent's debit equals the offspring's total energy. Checkpoint replay reproduces later births.

The seasonal sweep starts four healthy adults on day 60, then follows them for 365 days with the experimental 14-day starvation rule enabled. Each width and reproduction setting uses six weather sequences and two placement seeds.

| Width | Reproduction | Births across 12 runs | Deaths | Survivors |
|---|---|---:|---:|---:|
| 96 m | Off | 0 | 48 | 0 |
| 96 m | On | 7 | 53 | 2 |
| 192 m | Off | 0 | 48 | 0 |
| 192 m | On | 45 | 87 | 6 |

Births occurred in 6 of 12 runs on the smaller landscape and all 12 on the larger one. Survivors are an end-of-window total pooled across runs. Deaths can include newborns. A small number of survivors and a single cycle provide limited evidence about long-term persistence.

Regenerate the [seasonal runs](reproduction_trials.csv) with `python3 -m landscape.reproduction_trials`.

The original experiment used fixed-size juveniles. See [food-funded maturation](Maturation.md) for the current lifecycle and follow-up results.
