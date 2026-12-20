import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from lab import hydro
from landscape.hydrology import Catchment
from landscape.weather import calendar, forcing, parse_csv, DEFAULTS


CSV = 'day,rain_mm,demand_mm,temp_c\n' + ''.join(
    f'{i},1,3,22\n' for i in range(1, 366))


class WeatherTests(unittest.TestCase):
    def test_calendar_and_storms(self):
        w = Catchment()
        w.configure({'weather': 'seasonal'})
        def year(start):
            return [forcing(w, start+i)[0] for i in range(365)]
        rain = year(0)
        self.assertAlmostEqual(sum(rain), 500)
        self.assertEqual(sum(r > 0 for r in rain), 35)
        self.assertFalse(any(rain[180:]))
        self.assertNotEqual(rain, year(365))
        self.assertGreater(forcing(w, 90)[1], forcing(w, 270)[1])
        self.assertEqual(calendar(364), 'Year 1 · 30 Sep')
        self.assertEqual(calendar(365), 'Year 2 · 01 Oct')
        w.configure({'climate_seed': 1})
        self.assertNotEqual(rain, year(0))
        w.configure({'climate_seed': 0})
        self.assertEqual(rain, year(0))
        with self.assertRaises(ValueError):
            w.configure({'wet_days': 10})

    def test_csv_errors(self):
        for text in [CSV[:-15], CSV.replace('1,1,3', '2,1,3'),
                     CSV.replace(',3,', ',nan,'), CSV + '366,1,3,22\n']:
            with self.assertRaises(ValueError):
                parse_csv(text)

    def test_paired_replay(self):
        lab = hydro.HydroLab()
        lab.handle(dict(op='weather_file', text=CSV))
        lab.world.day = 364
        lab.handle(dict(op='branch'))
        lab.handle(dict(op='drought', days=2))
        with TemporaryDirectory() as folder, patch.object(hydro, 'SAVES', Path(folder)):
            name = lab.save()
            for _ in range(2):
                lab.handle(dict(op='step', days=3, pulse=5))
                self.assertEqual([r['rain'] for r in lab.world.history[-3:]], [5, 0, 1])
                self.assertEqual([r['rain'] for r in lab.control.history[-3:]], [1]*3)
                for w in (lab.world, lab.control):
                    self.assertLess(abs(w.residual()), 1e-7)
                if _:
                    np.testing.assert_array_equal(lab.world.upper, expected)
                expected = lab.world.upper.copy()
                lab.load(name)

    def test_legacy_defaults(self):
        lab = hydro.HydroLab()
        with TemporaryDirectory() as folder, patch.object(hydro, 'SAVES', Path(folder)):
            name = lab.save()
            path = Path(folder)/(name+'.npz')
            with np.load(path) as archive:
                data = dict(archive)
            state = json.loads(str(data['active']))
            for key in DEFAULTS:
                del state['settings'][key]
            del state['dry_until'], state['imported']
            data.update(active=json.dumps(state), version='H02-1')
            np.savez(path, **data)
            lab.load(name)
            self.assertEqual(lab.world.settings['annual'], 500)
            lab.world.step()
