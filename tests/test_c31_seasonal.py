from unittest import TestCase

from landscape.c31_seasonal import duplicate_daily, paired_outcomes, rain_mm, recovery_after
from landscape.c3_feeding import season, season_year
from landscape.scenario import build, scenario
from landscape.weather import DEFAULTS


class C31SeasonalTests(TestCase):
    def test_season_boundaries_follow_the_forcing_calendar(self):
        self.assertEqual(DEFAULTS['wet_days'], 180)
        self.assertEqual(season(179), 'wet')
        self.assertEqual(season(180), 'dry')
        self.assertEqual(season(364), 'dry')
        self.assertEqual(season(365), 'wet')
        self.assertEqual(season(544), 'wet')
        self.assertEqual(season(545), 'dry')
        self.assertEqual(season(729), 'dry')
        self.assertEqual(season(730), 'wet')
        self.assertEqual(season_year(364), 1)
        self.assertEqual(season_year(365), 2)
        self.assertEqual(season_year(730), 3)
        self.assertEqual(season(99, wet_days=100), 'wet')
        self.assertEqual(season(100, wet_days=100), 'dry')
        trial, _, _ = build(scenario())
        self.assertEqual(trial.world.settings['wet_days'], DEFAULTS['wet_days'])
        self.assertEqual(season(179, trial.world.settings['wet_days']), 'wet')
        self.assertEqual(season(180, trial.world.settings['wet_days']), 'dry')

    def test_rain_falls_only_inside_the_wet_window(self):
        self.assertGreaterEqual(rain_mm(0, 60), 0.)
        self.assertEqual(rain_mm(0, 180), 0.)
        self.assertEqual(rain_mm(0, 364), 0.)
        self.assertGreaterEqual(rain_mm(0, 365), 0.)
        self.assertEqual(rain_mm(0, 545), 0.)

    def test_recovery_separates_paid_maintenance_from_tissue(self):
        days = [
            dict(dawn_day=10, unpaid_maintenance_mj=1., reserve_mj=10., tissue_mj=10.),
            dict(dawn_day=11, unpaid_maintenance_mj=0., reserve_mj=100.05, tissue_mj=20.),
            dict(dawn_day=12, unpaid_maintenance_mj=0., reserve_mj=100.05, tissue_mj=487.66),
        ]
        for day in range(13, 26):
            days.append(dict(dawn_day=day, unpaid_maintenance_mj=0., reserve_mj=100.05, tissue_mj=487.66))
        result = recovery_after(days, 1, 'unpaid_maintenance_mj', 'reserve_mj', 'tissue_mj')
        self.assertEqual(result['first_paid_day'], 11)
        self.assertEqual(result['reserve_recovery_day'], 11)
        self.assertEqual(result['tissue_recovery_day'], 12)
        self.assertEqual(result['sustained_maintenance_day'], 24)
        self.assertFalse(result['unfinished'])

    def test_defaults_and_reserved_weather_stay(self):
        trial, _, _ = build(scenario())
        self.assertEqual(trial.bouts, 1)
        self.assertEqual(trial.movement.travel_m, 16.)
        self.assertEqual(trial.movement.vision_m, 16.)
        self.assertEqual(trial.movement.exploration, .1)
        self.assertGreater(trial.movement.cost_per_kg_m, 0.)
        with self.assertRaises(ValueError):
            scenario(weather_seed=6)
        with self.assertRaises(ValueError):
            scenario(weather_seed=7)

    def test_paired_outcomes_require_named_controls(self):
        summaries = []
        baseline = []
        for weather in range(6):
            for placement in range(2):
                baseline.append(dict(weather=weather, seed=placement, survivors=0, extinction_day=300))
                unlimited_alive = weather < 3
                summaries.append(dict(
                    weather=weather, seed=placement, arm='unlimited',
                    survivors=1 if unlimited_alive else 0,
                    extinction_day='' if unlimited_alive else 355,
                ))
                for arm in ('cap_1', 'cap_2', 'cap_3', 'local_route'):
                    cap3_alive = arm == 'cap_3' and weather == 0
                    summaries.append(dict(
                        weather=weather, seed=placement, arm=arm,
                        survivors=1 if cap3_alive else 0,
                        extinction_day='' if cap3_alive else 340,
                    ))
        rows = paired_outcomes(summaries, baseline)
        against_baseline = [row for row in rows if row['control'] == 'baseline_one_bout']
        self.assertTrue(any(row['outcome'] == 'rescue' and row['treatment'] == 'unlimited'
                            for row in against_baseline))
        self.assertTrue(any(row['outcome'] == 'both_die' and row['treatment'] == 'cap_1'
                            for row in against_baseline))
        self.assertFalse(any(row['outcome'] == 'rescue' and row['treatment'] == 'local_route'
                             for row in against_baseline))
        against_unlimited = [row for row in rows if row['control'] == 'unlimited_global']
        self.assertTrue(any(row['outcome'] == 'harm' and row['treatment'] == 'local_route' and row['weather'] == 0
                            for row in against_unlimited))
        self.assertTrue(any(row['outcome'] == 'both_die' and row['weather'] == 3
                            for row in against_unlimited))
        self.assertTrue(any(row['outcome'] == 'both_survive' and row['treatment'] == 'cap_3'
                            for row in against_unlimited))

    def test_duplicate_daily_compares_each_row(self):
        days = []
        for seed in (0, 1):
            days.append(dict(
                weather=0, seed=seed, arm='unlimited', dawn_day=60,
                intake_kg=4.4, stock_kg=10., path='', cells_used=1,
                unpaid_maintenance_mj=0., paid_maintenance_mj=33.35,
                reserve_mj=100.05, tissue_mj=487.66,
            ))
        matched = duplicate_daily(days)
        self.assertTrue(next(row['daily_match'] for row in matched if row['weather'] == 0 and row['arm'] == 'unlimited'))
        days[1] = dict(days[1], intake_kg=4.3)
        mismatched = duplicate_daily(days)
        self.assertFalse(next(row['daily_match'] for row in mismatched if row['weather'] == 0 and row['arm'] == 'unlimited'))
