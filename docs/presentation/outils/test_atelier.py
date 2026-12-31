"""Contrôles du montage publié, sans réseau ni régénération Blender."""
import json
import subprocess as sp
import unittest

from atelier import ATTENTE, MEDIA, PLANS, VOIX, durees, temps_du_geste


class Film(unittest.TestCase):
    def test_montage(self):
        meta = json.loads((MEDIA/'timelapse.json').read_text())
        plans = meta['atelier']
        self.assertEqual(len(plans), len(PLANS))
        self.assertEqual(sorted(set(row[1] for row in plans)), list(range(1,10)))
        fin = meta['reperes'][-1][0]
        self.assertLess(fin, meta['duree'])
        t = plans[0][0]
        scenes = json.loads((VOIX/'timings.json').read_text())
        secs = durees([(None, s['duree'], s['phrases']) for s in scenes])
        for plan, sec, scene, (etape, mini, _, titre, *_) in zip(plans, secs, scenes, PLANS):
            self.assertGreaterEqual(sec, max(mini, ATTENTE+scene['duree']))
            # chaque phrase est dans la séquence qu'elle décrit
            dites = [p for d, p in meta['phrases'] if t <= d < t+sec]
            self.assertEqual(dites, [p for _, p in scene['phrases']], titre)
            self.assertAlmostEqual(plan[0], t, places=2)
            self.assertEqual(plan[1:3], [etape, titre])
            t += sec
        self.assertAlmostEqual(t, fin, places=2)
        self.assertEqual(meta['phrases'], sorted(meta['phrases']))
        self.assertLess(meta['phrases'][-1][0], meta['duree'])
        streams = json.loads(sp.check_output([
            'ffprobe','-v','error','-show_entries','stream=codec_type,duration',
            '-of','json',str(MEDIA/'timelapse.mp4')]))['streams']
        expected = ['video','audio'] if meta.get('phrases') else ['video']
        self.assertCountEqual([row['codec_type'] for row in streams], expected)
        for row in streams:
            self.assertAlmostEqual(float(row['duration']),meta['duree'],delta=.2)

    def test_schema_cale_sur_les_phrases(self):
        bornes = [0, 5, 9, 11, 14]
        self.assertEqual([temps_du_geste(t, bornes) for t in (0, 2.5, 5, 9, 11)], [0, 1.5, 3, 6, 9])
        self.assertLess(temps_du_geste(14, bornes), 12)

    def test_sans_voix(self):
        self.assertEqual(durees([]), [p[1] for p in PLANS])


if __name__ == '__main__':
    unittest.main()
