"""La vidéo du boîtier, sa voix et ses textes restent d'accord. Sans rendu ni réseau."""
import json
import unittest

import boitier as B
import voix as V


class Boitier(unittest.TestCase):
    def setUp(self):
        self.infos = json.loads((B.MEDIA/'boitier.json').read_text()); self.T = B.voix()

    def test_textes_de_la_voix_a_jour(self):
        md = V.scenes((B.VOIX/'script.md').read_text())
        self.assertEqual([(n, t.split()) for n, t, _ in md], [(x['scene'], ' '.join(p for _, p in x['phrases']).split()) for x in self.T])

    def test_video_montee_avec_cette_voix(self):
        self.assertEqual([p for x in self.T for _, p in x['phrases']], [p for _, p in self.infos['phrases']])
        self.assertEqual([s[1] for s in B.SCENES], [n for _, n in self.infos['reperes']])
        self.assertAlmostEqual(self.infos['duree'], sum(x['duree']+B.ATTENTE for x in self.T), delta=len(self.T)/B.IPS)

    def test_textes_affiches_a_jour(self):
        attendu = [x.lstrip('!') for s in B.SCENES for _, x in s[3] or B.MOTS_MATIERE]+[' '.join(x) for x in B.MATIERES]
        self.assertEqual(self.infos['ecran'], attendu)

    def test_animation_jamais_hors_plage(self):
        for plages in (B.GESTES, B.OUVERTURE):
            bornes = [3*i for i in range(len(plages))]
            for t in range(0, 60): self.assertTrue(plages[0][0] <= B.suite(plages, bornes, t/2) < 20)


if __name__ == '__main__':
    unittest.main()
