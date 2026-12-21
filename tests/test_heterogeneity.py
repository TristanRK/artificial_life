import unittest
import numpy as np
import csv
from landscape.field_sites import target, OUT
from landscape.heterogeneity import compare, predict, summarise


class SiteTests(unittest.TestCase):
    def test_no_extrapolation_or_reversals(self):
        t = np.array([0.,.1,.4,.6])
        y = np.array([0.,2,5,9])
        self.assertEqual(target(t,y,.5),7)
        self.assertIsNone(target(t,y,1))
        self.assertIsNone(target(t,y[::-1],.5))
        self.assertIsNone(target(t, np.array([0.,2,1,9]),.5))

    def test_weight_and_unseen_category(self):
        train = [dict(site='a',mm60='1',texture='1')]*10 + [
                 dict(site='b',mm60='100',texture='2')]
        for features in ([], ['texture']):
            value = predict(train,[dict(texture='9')],features,'mm60')
            self.assertAlmostEqual(np.exp(value[0]),10.)

    def test_no_leakage(self):
        with (OUT/'ring_sites.csv').open() as f:
            rows = [r for r in csv.DictReader(f) if r['ring']=='1' and r['mm60']]
        self.assertEqual(len(rows),516)
        self.assertEqual(len({r['site'] for r in rows}),33)
        self.assertEqual({r['site'] for r in rows if r['code'] in ('1466','1516')},{'60'})
        self.assertEqual(len({r['code'] for r in rows}),516)
        original = compare(rows,'density+carbon','primary')
        self.assertEqual(len(original),17)
        for r in rows:
            if r['site']==original[0]['site']:
                r['mm60'] = str(float(r['mm60'])*2)
        changed = compare(rows,'density+carbon','primary')
        self.assertEqual(changed[0]['tests'],original[0]['tests'])
        # Altering other held-out rows cannot affect a prediction.
        train = [r for r in rows if r['site']!=original[0]['site'] and r['density']]
        test = [r for r in rows if r['site']==original[0]['site'] and r['density']]
        before = predict(train,test,['density'],'mm60')
        test[-1]['density']='9999'
        after = predict(train,test,['density'],'mm60')
        np.testing.assert_allclose(before[:-1],after[:-1])
        self.assertEqual(next(summarise(original))['tests'],278)
