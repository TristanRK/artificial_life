# H04 coexistence investigation

**The default valley shows deep-root dominance.** The shallow group
struggles alone and loses almost all remaining mass in the mixture.
Increasing storm frequency leaves pockets of shallow plants in some runs.
These trials provide no evidence of robust, sustained local coexistence.

## Year 15

Medians over five weather seeds. Mass is the spatial mean of shoots,
reserves and viable buds at year-end in g dry matter/m². Peak is the
maximum daily landscape mean of shoots during year 15 in the same units.
Values below 0.000001 are shown as trace. Dashes indicate absent groups.

| Treatment | Shallow mass | Deep mass | Shallow peak | Deep peak |
|---|---:|---:|---:|---:|
| Shallow alone | 0.094 | — | 4.90 | — |
| Deep alone | — | 19.3 | — | 59.3 |
| Both, default | trace | 18.9 | trace | 59.4 |
| Both, 70 events | 0.259 | 17.0 | 0.567 | 42.5 |
| Both, 300 wet days | trace | 38.3 | trace | 37.2 |
| Both, 750 mm | trace | 23.1 | trace | 92.3 |

The shallow monoculture started with 65 g/m². It retained positive mass in
only 7 of 144 cells per seed by year 15. With both groups present the
largest year-end shallow mean across seeds was below 4 × 10⁻²⁸.
Even the growing season peak was negligible. The model tests for exactly
zero dormant tissue before clearing tiny shoots, so a positive cell count
alone can be misleading. The trace label is for reporting only.

At 70 events, seeds 0, 2 and 3 retained 0.259–0.612 g/m² shallow mass.
Seed 1 lost it entirely and seed 4 retained traces. Only 2, 0, 1, 0 and
0 cells respectively had any positive living mass of both groups. Regional
persistence can come from different patches. Event number also changes
storm dates and sizes, so this is a schedule comparison.

## Introductions and controls

After five monoculture years, introduce the other group at 1% of its
standard starting pools (0.65 g/m² in every cell). Compare matched branches
with the resident retained or removed, keeping its water history. Median
introduced mass after ten more years, in g/m²

| Introduced group | Resident retained | Resident removed |
|---|---:|---:|
| Shallow | 1.96 × 10⁻²⁴ | 0.094 |
| Deep | 19.2 | 19.2 |

The shallow resident was already depleted and some deep resident cells were
empty. This measures landscape establishment, only partially testing invasion
of occupied habitat. A resident changes water extraction, canopy shading,
infiltration and shared growth limitation together. Removal cannot isolate
those pathways.

Swapping root fractions swapped outcomes. Giving both groups 60% shallow
requests produced identical trajectories, with median year-end mass 2.04
each. This checks label symmetry. Equal traits and starts do not demonstrate
a stabilising mechanism. In H04, soil evaporation draws shallow water first,
and the same root fractions govern both water requests and the moisture
test for regrowth. The next experiment should separate those two uses of
root depth and log uptake, reserve exhaustion and bud loss by soil profile.
Keep current defaults until the mechanism is understood.

## Reproduction and limits

Run `make -C landscape` then `python3 -m landscape.coexistence` from the
repository root to regenerate [800 annual records](coexistence.csv).
One 12 × 12 mixed valley, terrain seed 0, climate seeds 0–4, 500 mm in
35 events over 180 wet days unless specified. Each sensitivity changes
one setting. Water and dry mass checks run throughout. The small valley
reproduces the original warning case. Results need testing across terrain
seeds and grid sizes before generalisation. There is no dispersal or field
calibration.

CSV trial names refer to the original resident in resident_* and removed_*.
Year 6 is the first introduction year. In swap and equal the shallow and
deep columns track original group identities. Cell counts use positive
living mass, including traces. Litter is excluded throughout.
