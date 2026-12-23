# Does protecting travel energy improve annual recovery?

Protecting up to 0.05 MJ per grazer from the start reduced cumulative unpaid maintenance in all 120 matched runs. The mean deficit fell from 6,403 to 5,567 MJ per grazer over 365 days, a 13.1% reduction. This outcome includes maintenance forgone to retain travel energy.

| Width | Grazers | Annual unpaid maintenance without protection (MJ/grazer) | With protection (MJ/grazer) |
|---:|---:|---:|---:|
| 96 m | 1 | 5,228 | 4,472 |
| 96 m | 4 | 8,681 | 8,042 |
| 192 m | 1 | 4,017 | 2,860 |
| 192 m | 4 | 5,363 | 4,371 |
| 192 m | 16 | 8,726 | 8,088 |

In the first 60 days of returning rains, mean travel increased from 0 to 638 m per grazer, and mean unpaid maintenance fell from 1,995 to 1,622 MJ. A total of 43 of 624 buffered grazers ate at least one full maintenance ration during this period, versus zero controls. All 624 in each treatment reached the tissue floor at some point in the year. None subsequently recovered to 90% tissue capacity by the end of follow-up. Mobility helped animals obtain food but the improvement in intake was insufficient for substantial recovery by this endpoint.

## Design

Replay the [annual experiment](AnnualGrazing.md) with matched weather, placement, decision seed, intake ceiling, herd size and landscape width. Start with full tissue and liquid energy on model day 60. Use the existing directed policy, varying only its protected liquid balance (0 or 0.05 MJ). The protected amount comes from available energy and can be spent on movement. Record individual travel, full maintenance meals and unpaid maintenance during weather days 365–424 alongside the annual outcomes. The means above weight each run equally after averaging across its grazers. Individual recovery counts pool animals across runs. All 624 control summaries reproduce the earlier individual records.

The reserve is an experimental allocation rule. This paired comparison estimates the combined annual effect of its movement, feeding and vegetation feedbacks. The result supports using it as a sensitivity scenario when studying condition and mortality. The remaining rainy season lies beyond this annual observation window.

Run `python3 -m landscape.annual_travel` to regenerate the [individual results](annual_travel.csv).
