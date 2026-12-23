from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
import json
import numpy as np
from lab.ecosystem import EcosystemLab
from landscape.dispersal import clear


class EcosystemLabTests(TestCase):
    def setUp(self):
        self.lab = EcosystemLab()
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        patcher = mock.patch('lab.ecosystem.SAVES', Path(self.temp.name))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_paired_clearance(self):
        lab = self.lab
        lab.handle(dict(op='reset',day=365,n=12,seed=2))
        original = lab.world.plants.copy()
        expected = original.copy()
        clear(expected)
        ids = [12*y+x for y in range(4,8) for x in range(4,8)]
        f = lab.handle(dict(op='clear',cells=ids))
        np.testing.assert_array_equal(lab.world.plants,expected)
        np.testing.assert_array_equal(lab.control.plants,original)
        self.assertTrue(all(f['active']['layers']['composition'][i]==-1 for i in ids))
        lab.handle(dict(op='barrier',box=[4,8,4,8]))
        f = lab.handle(dict(op='advance',days=180))
        self.assertFalse(lab.world.plants[:3,:,4:8,4:8].any())
        self.assertTrue(lab.control.plants[:3,:,4:8,4:8].any())
        self.assertEqual(f['day'],545)
        json.dumps(f,allow_nan=False)

    def test_checkpoint_pair(self):
        lab = self.lab
        lab.handle(dict(op='drought',days=730))
        lab.handle(dict(op='movement',mode='seeds'))
        lab.handle(dict(op='barrier',box=[0,2,0,3]))
        lab.handle(dict(op='advance',days=30))
        saved = lab.handle(dict(op='save'))['saves'][0]
        expected = lab.handle(dict(op='advance',days=90))
        lab.handle(dict(op='reset',n=24,day=0,seed=8))
        lab.handle(dict(op='load',name=saved))
        self.assertEqual(expected,lab.handle(dict(op='advance',days=90)))
        self.assertEqual(expected['active']['dry'],610)
        self.assertEqual(expected['control']['dry'],0)
        lab.handle(dict(op='branch'))
        lab.handle(dict(op='movement',mode='off'))
        self.assertEqual(lab.control.movement,'seeds')

    def test_validation(self):
        lab = self.lab
        start = lab.frame()
        for msg in [dict(op='advance',days=-1),dict(op='load',name='../missing'),
                    dict(op='clear',cells=[0,144]),dict(op='movement',mode='all'),
                    dict(op='drought',days=731),dict(op='reset',seed=-1,n=12,day=0)]:
            with self.assertRaises(ValueError):
                lab.handle(msg)
            self.assertEqual(lab.frame(),start)

    def test_grazer_release_branch_and_replay(self):
        lab = self.lab
        released = lab.handle(dict(op='release_grazers',count=4))
        self.assertEqual(len(released['active']['grazers']),4)
        self.assertEqual(released['control']['grazers'],[])
        saved = lab.save()
        expected = lab.handle(dict(op='advance',days=10))
        self.assertEqual(len(lab.active_trial.history),40)
        lab.load(saved)
        self.assertEqual(expected,lab.handle(dict(op='advance',days=10)))
        lab.handle(dict(op='branch'))
        frame = lab.handle(dict(op='advance',days=5))
        self.assertEqual(frame['active'],frame['control'])

    def test_load_legacy_pair(self):
        from zipfile import ZipFile

        lab = self.lab
        expected = lab.frame()
        root = Path(self.temp.name)
        with ZipFile(root/'Day legacy.zip','w') as archive:
            archive.writestr('fork',str(lab.fork))
            for key,world in [('active',lab.world),('control',lab.control)]:
                world.save(root/key)
                archive.write(root/key,key)
        lab.handle(dict(op='release_grazers',count=1))
        lab.load('Day legacy')
        self.assertEqual(lab.frame()['active'],expected['active'])
        self.assertEqual(lab.frame()['control'],expected['control'])
