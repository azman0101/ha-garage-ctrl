"""Contrôles du montage publié, sans réseau ni régénération Blender."""
import json
import shutil
import subprocess as sp
import tempfile
import unittest
from pathlib import Path

from atelier import ATTENTE, MEDIA, PLANS, VOIX, durees, temps_du_geste, voix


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

    def test_ordre_b1(self):
        """Doc D : J2, contrôles sans U1, décharge de C4, puis U1 et le second essai."""
        vues = [p[2] for p in PLANS if p[2]]
        ordre = ['j2_dos', 'courts', 'labo', 'decharge', 'u1_aligner', 'u1_dos', 'essai_u1', 'batterie']
        self.assertEqual([v for v in vues if v in ordre], ordre)
        textes = {p[2]: p[3]+p[4]+p[5] for p in PLANS}
        for vue, valeur in (('labo', '50\xa0mA'), ('decharge', '0,1\xa0V'), ('essai_u1', '200\xa0mA')):
            self.assertIn(valeur, textes[vue])

    def test_aucun_trou_de_narration(self):
        """Une séquence muette au milieu du film est une régression."""
        log = sp.run(['ffmpeg','-hide_banner','-nostats','-i',str(MEDIA/'timelapse.mp4'),'-vn',
                      '-af','silencedetect=noise=-45dB:d=2.5','-f','null','-'],capture_output=True,text=True,check=True).stderr
        self.assertEqual([l for l in log.splitlines() if 'silence_duration' in l], [])

    def test_schema_cale_sur_les_phrases(self):
        bornes = [0, 5, 9, 11, 14]
        self.assertEqual([temps_du_geste(t, bornes) for t in (0, 2.5, 5, 9, 11)], [0, 1.5, 3, 6, 9])
        self.assertLess(temps_du_geste(14, bornes), 12)

    def test_muet_et_jeu_incomplet(self):
        """timings.json est versionné : sa présence ne prouve pas que les prises sont là."""
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            shutil.copy(VOIX/'timings.json', d)
            self.assertEqual(durees(voix(muet=True, dossier=d)), [p[1] for p in PLANS])
            with self.assertRaisesRegex(ValueError, 'WAV absents : recue, '):
                voix(dossier=d)
            for s in json.loads((d/'timings.json').read_text())[:-1]:
                (d/(s['scene']+'.wav')).touch()
            with self.assertRaisesRegex(ValueError, 'WAV absents : batterie$'):
                voix(dossier=d)
            (d/(PLANS[-1][2]+'.wav')).touch()
            self.assertEqual(len(voix(dossier=d)), len(PLANS))


if __name__ == '__main__':
    unittest.main()
