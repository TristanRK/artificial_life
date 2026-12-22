import json
import struct
import unittest
import numpy as np
from lab.ecosystem import EcosystemLab, pack_frame
from lab.ecosystem_validation import same_pair


class ReadinessTests(unittest.TestCase):
    def test_lossless_frames(self):
        lab = EcosystemLab()
        for n,day in ((12,0),(24,120),(48,365)):
            lab.reset(1,n,day)
            lab.world.set_movement('seeds',(1,3,0,2))
            frame = lab.frame('Paired · Δ')
            original = json.loads(json.dumps(frame))
            packed = pack_frame(frame)
            offset = struct.unpack_from('<I',packed)[0]+4
            self.assertEqual(offset%8,0)
            decoded = json.loads(packed[4:offset])
            data = np.frombuffer(packed,dtype='<f8',offset=offset)
            for side in ('active','control'):
                plot = decoded[side]
                plot['layers'] = {}
                for key in plot.pop('keys'):
                    plot['layers'][key] = data[:n*n].tolist()
                    data = data[n*n:]
                count = plot.pop('samples')*5
                plot['series'] = data[:count].reshape(-1,5).tolist()
                data = data[count:]
            self.assertEqual(len(data),0)
            self.assertEqual(decoded,original)
            self.assertEqual(original,json.loads(json.dumps(frame)))

    def test_replay_comparison_includes_hidden_pools(self):
        a,b = EcosystemLab(),EcosystemLab()
        same_pair(a,b)
        b.control.plants[1,0,0,0] += .01
        with self.assertRaises(AssertionError):
            same_pair(a,b)
