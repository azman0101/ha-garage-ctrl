"""Signaux synthetiques : les durees viennent de firmware/came-test/came.h, le meme fichier que le firmware."""
import contextlib
import io
import secrets
import subprocess as sp
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE/'scripts'))
import analyse_capture as ac  # noqa: E402

DEBIT, CENTRE = 2e6, 434.17e6


class Analyse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory()
        cls.d = Path(cls.t.name)
        (cls.d/'m.cpp').write_text('#include <cstdio>\n#include <cstdlib>\n#include "came.h"\nint main(int, char **v) { came_seg_t s[CAME_MAX_SEG];'
                                   'size_t n = came_encode(strtoul(v[1], 0, 10), atoi(v[2]), s); for (size_t i = 0; i < n; i++) printf("%d %d\\n", s[i].level, (int) s[i].us); }')
        sp.run(['g++', '-std=c++17', '-I', RACINE/'firmware/came-test', cls.d/'m.cpp', '-o', cls.d/'m'], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.t.cleanup()

    def setUp(self):
        self.rng = np.random.default_rng(1)

    def trame(self, code, bits=24):
        out = sp.run([self.d/'m', str(code), str(bits)], capture_output=True, text=True, check=True).stdout
        return [tuple(map(int, l.split())) for l in out.splitlines()]

    def capture(self, code=None, bits=24, reps=20, echelle=1., allonge=0, debut=.4, fin=.4, amplitude=500, bruit=20,
                ecart=0, sequences=1, coupe=None, nom='c.sc16q11'):
        """Ecrit une capture. allonge : us ajoutees a chaque impulsion et retirees au silence suivant."""
        code = secrets.randbelow(2**bits) if code is None else code
        seg = self.trame(code, bits) * reps
        porte = [np.zeros(int(debut * DEBIT))]
        for _ in range(sequences):
            t = np.concatenate([[0], np.cumsum([us * echelle for _, us in seg])])
            env = np.zeros(int(t[-1] * DEBIT / 1e6) + 400)
            for (niveau, _), a, b in zip(seg, t, t[1:]):
                if niveau: env[int(a * DEBIT / 1e6):int((b + allonge) * DEBIT / 1e6)] = 1
            porte += [env, np.zeros(int(fin * DEBIT))]
        env = np.concatenate(porte)
        n = np.arange(len(env))
        f = ac.PORTEUSE - CENTRE + ecart
        z = amplitude * env * np.exp(2j * np.pi * f / DEBIT * n)
        z = z + self.rng.normal(0, bruit, len(z)) + 1j * self.rng.normal(0, bruit, len(z))
        z += 30                                                     # composante continue de la bladeRF
        if coupe: z = z[int(coupe[0] * DEBIT):int(coupe[1] * DEBIT)]
        iq = np.clip(np.round(np.stack([z.real, z.imag], 1)), -2048, 2047).astype('<i2')
        p = self.d/nom
        iq.tofile(p)
        self.code = code
        return p

    def ecarts(self, r):
        return ' | '.join(t for e, t in r.lignes if e == 'ECART')

    def test_correct(self):
        for bits in (24, 12):
            for code in (None, 0, 2**bits - 1):       # y compris tous les bits egaux
                r = ac.analyse(self.capture(code, bits))
                self.assertEqual((r.retour, self.ecarts(r)), (0, ''))
                self.assertIn(('info', f'{bits} bits par trame'), r.lignes)
                self.assertTrue(any('929,3' in t if bits == 24 else '522,6' in t for _, t in r.lignes))

    def test_bruite(self):
        r = ac.analyse(self.capture(amplitude=150, bruit=100))      # 1,8 dB de rapport signal a bruit avant filtrage
        self.assertEqual((r.retour, self.ecarts(r)), (0, ''))

    def test_emetteur_decale(self):
        r = ac.analyse(self.capture(ecart=75e3, allonge=30))        # resonateur a +75 kHz, impulsions etirees de 30 us
        self.assertEqual((r.retour, self.ecarts(r)), (0, ''))
        self.assertTrue(any('(75 kHz' in t for _, t in r.lignes))

    def test_bruit_seul(self):
        for amplitude in (0, 60):                                   # absent, ou noye dans le bruit : ne rien conclure
            r = ac.analyse(self.capture(amplitude=amplitude, bruit=100))
            self.assertEqual((r.retour, r.lignes), (2, []))
            self.assertIn('trop faible', r.inutilisable)

    def test_autre_signal(self):
        """Une prise telecommandee ou un capteur meteo n'est pas une trame CAME."""
        self.trame = lambda code, bits: [(0, 9000)] + [(i % 2, 500) for i in range(1, 60)]
        r = ac.analyse(self.capture())
        self.assertEqual(r.retour, 2)
        self.assertIn('aucune trame CAME', r.inutilisable)

    def test_tronque(self):
        for coupe, ou in (((.7, 1.7), 'au début'), ((0, .9), 'à la fin')):
            r = ac.analyse(self.capture(coupe=coupe))
            self.assertEqual(r.retour, 1)
            self.assertIn('capture tronquée ' + ou, self.ecarts(r))

    def test_emission_incomplete(self):
        r = ac.analyse(self.capture(reps=13))
        self.assertIn('13 trames complètes sur 13, attendu 20', self.ecarts(r))
        self.assertNotIn('tronquée', self.ecarts(r))                # l'emission est en cause, pas la capture

    def test_sature(self):
        r = ac.analyse(self.capture(amplitude=4000))
        self.assertEqual(r.retour, 1)
        self.assertIn('écrêtage', self.ecarts(r))

    def test_mauvaise_duree(self):
        r = ac.analyse(self.capture(echelle=1.1))                   # tout 10 % trop lent
        self.assertIn('période', self.ecarts(r))
        self.assertIn('durée visible', self.ecarts(r))
        r = ac.analyse(self.capture(code=0x5A5A5A, allonge=120))    # periode juste, impulsions trop longues
        self.assertNotIn('période', self.ecarts(r))
        self.assertIn('impulsion courte', self.ecarts(r))

    def test_sequence_en_trop(self):
        r = ac.analyse(self.capture(sequences=2))
        self.assertIn('2 séquence(s) CAME', self.ecarts(r))

    def test_trames_differentes(self):
        """Une trame sur 20 avec un autre code : defaut d'emission."""
        bonne, autre = self.trame(0xA5C3F4), self.trame(0xA5C3F5)
        self.trame = lambda code, bits: bonne * 10 + autre + bonne * 9
        self.assertIn('toutes identiques', self.ecarts(ac.analyse(self.capture(reps=1))))

    def test_mauvais_format(self):
        p = self.d/'x'
        (self.rng.integers(-30000, 30000, 1_000_000)).astype('<i2').tofile(p)
        self.assertIn('SC16 Q11', ac.analyse(p).inutilisable)
        p.write_bytes(b'')
        self.assertEqual(ac.analyse(p).retour, 2)

    def test_code_jamais_affiche(self):
        a, b = self.capture(0xA5C3F4, nom='a'), self.capture(0x5A3C0F, nom='b')
        avant = sorted(p.name for p in self.d.iterdir())
        s = io.StringIO()
        with contextlib.redirect_stdout(s), contextlib.redirect_stderr(s):
            self.assertEqual(ac.main([str(a), str(b)]), 0)
            print(ac.analyse(a))
        texte = s.getvalue().lower()
        self.assertIn('2 code(s) différent(s)', texte)
        self.assertNotIn('code=', texte)
        for c in (0xA5C3F4, 0x5A3C0F):
            b2 = f'{c:024b}'
            for forme in (f'{c:x}', str(c), b2, ', '.join(b2), ', '.join('true' if x == '1' else 'false' for x in b2[:6])):
                self.assertNotIn(forme, texte)
        self.assertEqual(sorted(p.name for p in self.d.iterdir()), avant)


if __name__ == '__main__':
    unittest.main()
