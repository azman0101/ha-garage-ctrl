"""Contrôles du montage publié, sans réseau ni régénération Blender."""
import json
import subprocess as sp
import unittest

from atelier import MEDIA, PLANS


class Film(unittest.TestCase):
    def test_montage(self):
        meta = json.loads((MEDIA/'timelapse.json').read_text())
        plans = meta['atelier']
        self.assertEqual(len(plans), len(PLANS))
        self.assertEqual(sorted(set(row[1] for row in plans)), list(range(1,10)))
        fin = meta['reperes'][-1][0]
        self.assertLess(fin, meta['duree'])
        t = plans[0][0]
        for plan, (etape, sec, _, titre, *_) in zip(plans, PLANS):
            self.assertAlmostEqual(plan[0], t, places=2)
            self.assertEqual(plan[1:3], [etape, titre])
            t += sec
        self.assertAlmostEqual(t, fin, places=2)
        for start, _ in meta.get('phrases', []):
            self.assertFalse(plans[0][0] <= start < fin)
            self.assertLess(start, meta['duree'])
        streams = json.loads(sp.check_output([
            'ffprobe','-v','error','-show_entries','stream=codec_type,duration',
            '-of','json',str(MEDIA/'timelapse.mp4')]))['streams']
        expected = ['video','audio'] if meta.get('phrases') else ['video']
        self.assertCountEqual([row['codec_type'] for row in streams], expected)
        for row in streams:
            self.assertAlmostEqual(float(row['duration']),meta['duree'],delta=.2)


if __name__ == '__main__':
    unittest.main()
