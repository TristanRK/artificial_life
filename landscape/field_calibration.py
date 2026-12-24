"""Compare kept experimental defaults with cited field and stocking sources."""
from csv import DictReader
from statistics import mean

from .density import TRAITS
from .foraging import Movement
from .grazing import (
    BREEDING_DAYS, GROWTH_MJ_PER_KG, JUVENILE_APPETITE, MAX_GROWTH_KG,
    NEWBORN_SCALE, Physiology,
)
from .hatfield import YIELDS
from .spatial_check import OUT, write

# Transcribed from sources re-read for this check. Empty field values are missing.
SHEPSTONE = dict(body_kg=185., maintenance_mj=33.35, intake_pct=2.39, digestibility_pct=51.,
                 male_kg=235., male_mj=39.21, male_intake_pct=2.21)
ETOSHA = dict(intake_kg=4.36, digestibility_pct=53.5, nonpregnant_cow_kg=183.,
              pregnant_cow_kg=223., yearling_kg=107., assumed_birth_kg=23.,
              kruger_birth_kg=21.74, zululand_birth_kg=(24., 25.),
              applied_gain_kg=0.230, kruger_gain_kg=(0.247, 0.265),
              zululand_gain_kg=(0.242, 0.248), gestation_days=260.)
HATFIELD_KG_HA = {(2016, 'spring'): (744, 624, 459, 222),
                  (2016, 'summer'): (2164, 2258, 2064, 679),
                  (2017, 'spring'): (659, 719, 576, 171),
                  (2017, 'summer'): (1257, 1124, 1107, 346)}


def harvest_mae(name):
    with (OUT / name).open() as handle:
        rows = list(DictReader(handle))
    scores = {}
    keys = ('rule',) if 'mode' not in rows[0] else ('mode', 'rule')
    for key in sorted({tuple(row[k] for k in keys) for row in rows}):
        subset = [row for row in rows if tuple(row[k] for k in keys) == key]
        scores[key] = mean(abs(float(row['simulated']) - float(row['field'])) for row in subset)
    return scores


def comparisons():
    traits = Physiology(tissue_fraction=.1)
    movement = Movement()
    hatfield = harvest_mae('hatfield_comparison.csv')
    weather = harvest_mae('weather_comparison.csv')
    rows = [
        row('body_kg', traits.body_kg, 'kg', SHEPSTONE['body_kg'], 'kg',
            'Shepstone et al. 2025 Appendix 2 female', 'match',
            'Stocking-model female mass. Etosha non-pregnant cows were 183 kg.'),
        row('maintenance_mj', traits.maintenance_mj, 'MJ/day', SHEPSTONE['maintenance_mj'], 'MJ/day',
            'Shepstone et al. 2025 Appendix 2 female', 'match',
            'Stocking-model metabolisable-energy requirement.'),
        row('reference_intake_pct', 2.39, '% body mass', SHEPSTONE['intake_pct'], '% body mass',
            'Shepstone et al. 2025 Appendix 2 female', 'match',
            'Reference intake is derived from this stocking estimate.'),
        row('digestibility', traits.digestibility * 100, '%', SHEPSTONE['digestibility_pct'], '%',
            'Shepstone et al. 2025 Appendix 2 female', 'match',
            'Apparent dry-season digestibility in the stocking table.'),
        row('male_body_kg', '', 'kg', SHEPSTONE['male_kg'], 'kg',
            'Shepstone et al. 2025 Appendix 2 male', 'not_modelled',
            'The model uses one 185 kg grazer.'),
        row('etosha_nonpregnant_cow_kg', traits.body_kg, 'kg', ETOSHA['nonpregnant_cow_kg'], 'kg',
            'Berry 1980 Table 5.1', 'near',
            'Immobilised non-pregnant adult cows. Pregnant cows were 223 kg.'),
        row('pregnancy_mass', traits.body_kg, 'kg', ETOSHA['pregnant_cow_kg'], 'kg',
            'Berry 1980 Table 5.1', 'not_modelled',
            'Body mass stays at the adult reference during the breeding rule.'),
        row('etosha_intake_kg', traits.body_kg * .0239, 'kg/day', ETOSHA['intake_kg'], 'kg/day',
            'Berry 1980 population estimate', 'scale_check',
            '4.36 kg is a population average, not a female measurement.'),
        row('etosha_digestibility', traits.digestibility * 100, '%', ETOSHA['digestibility_pct'], '%',
            'Berry 1980 intake and faeces estimate', 'near',
            'Different method from the stocking-table 51%.'),
        row('intake_ceiling_pct', round(traits.max_fraction * 100, 1), '% body mass', SHEPSTONE['intake_pct'],
            '% body mass', 'Shepstone et al. 2025 Appendix 2 female', 'experimental',
            'The 2.8% ceiling sits above the 2.39% reference intake.'),
        row('newborn_kg', traits.body_kg * NEWBORN_SCALE, 'kg', ETOSHA['kruger_birth_kg'], 'kg',
            'Berry 1980 citing Braack 1973', 'mismatch',
            'Berry did not weigh Etosha newborns. Zululand births were cited as 24-25 kg. Berry assumed 23 kg.'),
        row('yearling_target_kg', traits.body_kg, 'kg', ETOSHA['yearling_kg'], 'kg',
            'Berry 1980 immobilised yearlings', 'not_comparable',
            'The model matures at the adult reference mass, not at yearling mass.'),
        row('growth_cap_kg', MAX_GROWTH_KG, 'kg/day', ETOSHA['applied_gain_kg'], 'kg/day',
            'Berry 1980 applied first-year gain', 'mismatch',
            'The cap is a daily maximum. Berry applied 0.230 kg/day and cited Kruger 0.247/0.265 and Zululand 0.242/0.248.'),
        row('growth_cost_mj_per_kg', GROWTH_MJ_PER_KG, 'MJ/kg', '', 'MJ/kg',
            'no like-for-like wildebeest measurement', 'missing_field',
            'Berry growth energy uses domestic formulae and is not the model growth debit.'),
        row('juvenile_appetite', JUVENILE_APPETITE, 'multiplier', '', 'multiplier',
            'no field source retrieved', 'missing_field',
            'No wildebeest juvenile intake multiplier was found.'),
        row('breeding_days', BREEDING_DAYS, 'days', ETOSHA['gestation_days'], 'days',
            'Berry 1980 one marked cow', 'not_comparable',
            'The 60-day rule is a condition streak. Gestation is not modelled.'),
        row('starvation_days', 14, 'days', '', 'days',
            'no survival-duration source retrieved', 'missing_field',
            'Real survival evidence for the unpaid-day window remains missing.'),
        row('tissue_mj_per_kg', traits.tissue_mj_per_kg, 'MJ/kg', '', 'MJ/kg',
            'National Academies cattle chapter', 'missing_source',
            'The cattle page could not be retrieved. Wildebeest tissue composition is missing.'),
        row('storage_efficiency', traits.storage_efficiency, 'fraction', '', 'fraction',
            'no field source retrieved', 'missing_field',
            'The 0.7 efficiency remains a scenario.'),
        row('tissue_fraction', .1, 'fraction', '', 'fraction',
            'no field source retrieved', 'missing_field',
            'The 10% mobilisable pool is an experimental choice.'),
        row('travel_m', movement.travel_m, 'm', '', 'm',
            'no daily feeding-distance value extracted', 'missing_field',
            'The 16 m step is a local feeding decision. Berry reports a bull 15 km from water, a different movement.'),
        row('travel_cost_220kg', round(movement.cost_per_kg_m * 220 * 1000, 2), 'MJ/km', '', 'MJ/km',
            'wildebeest locomotion study', 'missing_source',
            'The locomotion PDF could not be retrieved. Earlier notes quote 0.379 MJ/km at 220 kg.'),
        row('residual_g_m2', 10., 'g/m2', '', 'g/m2',
            'no residual-after-grazing source retrieved', 'missing_field',
            'Hatfield harvests measure cut biomass, not an ungrazed remainder.'),
        row('hatfield_harvest_mae_current', round(hatfield[('native',)], 1), 'g/m2', 0., 'g/m2',
            'Magandana et al. 2020 Table 5', 'mismatch',
            'Mean absolute error across 16 treatment means. Ambient field means exceed the model maxima.'),
        row('hatfield_harvest_mae_access', round(hatfield[('access',)], 1), 'g/m2', 0., 'g/m2',
            'Magandana et al. 2020 Table 5', 'mismatch',
            'Mean absolute error across 16 treatment means.'),
        row('hatfield_rain_mae_current', round(weather[('rain', 'native')], 1), 'g/m2', 0., 'g/m2',
            'Magandana et al. 2020 Table 5 with daily grid rain', 'mismatch',
            'Daily rain lowers harvest error and still misses the field means.'),
        row('plant_species', 'fast/saver', '', '', '',
            'no measured species identity', 'missing_field',
            'Neither density strategy has been matched to a measured grass species.'),
        row('fast_demand', TRAITS['fast'][0], 'coefficient', '', '',
            'no field demand coefficient', 'missing_field',
            'Plant demand, stress loss and reserve allocation remain experimental.'),
    ]
    return rows


def row(parameter, model, model_unit, field, field_unit, source, outcome, note):
    return dict(parameter=parameter, model=model, model_unit=model_unit, field=field,
                field_unit=field_unit, source=source, outcome=outcome, note=note)


if __name__ == '__main__':
    assert YIELDS == HATFIELD_KG_HA
    write('field_calibration.csv', comparisons())
