import unittest
from datetime import date,timedelta
import numpy as np
from landscape.field_weather import demand,wind2,read,OUT
from landscape.field_replay import layers
from landscape.weather import parse_csv


class FieldWeatherTests(unittest.TestCase):
    def test_fao56_uccle(self):
        # FAO 56 worked daily example, using equivalent mean RH and measured Rs.
        self.assertAlmostEqual(wind2(10/3.6,10),2.078,places=2)
        value = demand(date(2023,7,6),50.8,100,12.3,21.5,100*1.409/1.997,2.078,17/.77)
        self.assertAlmostEqual(value,3.88,places=2)
        with self.assertRaises(ValueError):
            demand(date(2023,7,6),50.8,100,12.3,21.5,-999,2.078,22.)

    def test_continuity_and_import(self):
        for name,start,n in [('stillwater.csv',date(2022,5,1),153),
                             ('hatfield_weather.csv',date(2016,9,1),730)]:
            rows = read(name)
            self.assertEqual([r['date'] for r in rows],
                             [(start+timedelta(days=i)).isoformat() for i in range(n)])
            self.assertTrue(all(0<=float(r['demand_mm'])<=50 for r in rows))
        lab = parse_csv((OUT/'hatfield_lab.csv').read_text())
        self.assertEqual(len(lab),365)
        for record,source in zip(lab,rows[30:395]):
            self.assertEqual(record,[float(source[k]) for k in ('rain_mm','demand_mm','temp_c')])

    def test_depths_and_missing_values(self):
        rows = read('stillwater.csv')
        a = np.array([layers(r) for r in rows])
        np.testing.assert_array_equal(np.isnan(a).sum(axis=0),[2,0])
        self.assertAlmostEqual(a[0,0],.375*(.246+.367)+.25*.402)
        self.assertAlmostEqual(a[0,1],.1875*.402+.5*.466+.3125*.431)
