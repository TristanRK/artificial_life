# Phase 3D.2 · How long does a grazer take to regain condition?

The Phase 3D.1 grazer loses 17.08 kg (9.2% of starting mass) after 30 days at half maintenance. Full restoration of tissue and liquid energy takes 130 days. Eight deterministic feeding experiments tested how strongly this result depends on assumed physiology. Each changes one input and uses the same feeding engine. Run `python3 -m landscape.recovery_sensitivity` to regenerate the [results](recovery_sensitivity.csv).

| Change from baseline | Mass lost by day 30 (kg) | Recovery (days) |
|---|---:|---:|
| Baseline | 17.08 | 130 |
| Refeeding intake ceiling +10% | 17.08 | 78 |
| Refeeding intake ceiling +20% | 17.08 | 55 |
| Maintenance during restriction −10% | 13.28 | 105 |
| Storage efficiency 60% / 80% | 17.08 / 17.08 | 149 / 116 |
| Tissue energy 22 / 30 MJ per kg | 18.50 / 15.01 | 120 / 130 |

At baseline, feeding supplies at most 39.07 MJ/day against 33.35 MJ/day of maintenance. A 10% rise in intake raises the surplus from 5.72 to 9.63 MJ/day. At 22 MJ/kg the tissue pool empties during restriction. The shorter recovery reflects its smaller starting energy content and the model's treatment of unpaid maintenance after exhaustion.

## Evidence and interpretation

In Etosha, eight of ten wet-season wildebeest had marrow fat above 88%, and six of ten dry-season animals had marrow fat above 78%. These are tissue-specific measurements from seasonal samples with different reporting thresholds. Estimating a seasonal change in whole-body mass or a recovery time would require repeated weights or an independently validated conversion. [Etosha wildebeest ecology study](https://the-eis.com/elibrary/sites/default/files/downloads/literature/Aspects%20of%20wildebeest%20Connochaetes%20taurinus%20ecology%20in%20the%20Etosha%20National%20Park_1997.pdf)

Growing red deer stags fed 70% of control intake in winter subsequently ate more, gained weight faster and converted food more efficiently during summer refeeding. A female red deer study also detected seasonal variation in heart rate after accounting for activity and diet. These observations motivate testing appetite and maintenance responses. The numerical multipliers above are exploratory choices for adult wildebeest. [Stag restriction and refeeding](https://www.cambridge.org/core/journals/british-journal-of-nutrition/article/winter-food-restriction-and-summer-compensation-in-red-deer-stags-cervus-elaphus/65C41B9A1BC5763DBB8E1733612716B8) · [Female red deer seasonal physiology](https://www.over-reeen.nl/Portals/0/artikelen/fysiologie_ree/engels/regulation_of_heart_rate_and_rumen_temperature_in_red_deer.pdf)

Fat, protein and water contribute differently to observed weight change. The existing 26.36 MJ/kg coefficient represents mixed cattle tissue. A single density cannot identify when a wildebeest switches from fat to muscle mobilisation. Longitudinal adult mass, intake and an independent measure of fat or lean tissue would constrain those processes. [National Academies body composition and energy estimates](https://www.ncbi.nlm.nih.gov/books/NBK600598/)

Treat 130 days as a conditional benchmark. The strongest test would pair adult wildebeest intake during refeeding with serial mass and condition observations. Carry the uncertainty in intake through future seasonal trials before using condition to assign mortality.
