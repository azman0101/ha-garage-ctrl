"""Contrôles du montage publié, sans réseau ni régénération Blender."""
import json
import shutil
import subprocess as sp
import tempfile
import unittest
from pathlib import Path

from atelier import ATTENTE, LECTURE, PAUSES, MEDIA, PLANS, VOIX, durees, temps_du_geste, voix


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

    def test_revision_b1(self):
        meta = json.loads((MEDIA/'timelapse.json').read_text())
        chapitres = {nom: t for t, nom in meta['reperes']}
        debut = chapitres['Révision B → B.1']
        fin = chapitres['Le reste du projet']
        self.assertLess(chapitres['Vrai historique'], debut)
        self.assertLess(debut, fin)
        self.assertFalse(any(debut <= t < fin for t, _ in meta['phrases']))
        self.assertEqual(len([t for t, _ in meta['cartons'] if debut <= t < fin]), 3)
        plans = meta['atelier']
        self.assertEqual([p[1] for p in plans], [1,2,2,3,4,5,6,7,7,7,8,9])
        self.assertIn('sans U1', plans[4][2])
        self.assertIn('50', plans[4][3])
        self.assertIn('0,1 V', plans[4][4])
        self.assertIn('200 mA', plans[10][4])
        page = (MEDIA.parent/'index.html').read_text()
        for t, texte in meta['cartons']:
            self.assertIn(f'data-t="{t}">À l’écran · '+texte, page)

    def test_schema_cale_sur_les_phrases(self):
        bornes = [0, 5, 9, 11, 14]
        self.assertEqual([temps_du_geste(t, bornes) for t in (0, 2.5, 5, 9, 11)], [0, 1.5, 3, 6, 9])
        self.assertLess(temps_du_geste(14, bornes), 12)

    def test_muet_et_jeu_incomplet(self):
        """timings.json est versionné : sa présence ne prouve pas que les prises sont là."""
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            shutil.copy(VOIX/'timings.json', d)
            self.assertEqual(durees(voix(muet=True, dossier=d)), [p[1]+(LECTURE if p[2] in PAUSES else 0) for p in PLANS])
            with self.assertRaisesRegex(ValueError, 'WAV absents : recue, '):
                voix(dossier=d)
            for s in json.loads((d/'timings.json').read_text())[:-1]:
                (d/(s['scene']+'.wav')).touch()
            with self.assertRaisesRegex(ValueError, 'WAV absents : batterie$'):
                voix(dossier=d)
            (d/'batterie.wav').touch()
            self.assertEqual(len(voix(dossier=d)), len(PLANS))


if __name__ == '__main__':
    unittest.main()
