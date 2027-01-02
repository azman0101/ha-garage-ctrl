#!/usr/bin/env python3
"""Essais avec un multimètre simulé : python3 -m unittest discover -s outils/mesures"""
import io
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
import time
import unittest

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import mesures  # noqa: E402
from simulateur import Faux  # noqa: E402


class Chaine(unittest.TestCase):
    """Le vrai programme « lire », dans son propre processus, devant l'appareil simulé."""
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.journal = pathlib.Path(d.name) / 'journal'
        self.faux = Faux()
        self.addCleanup(self.faux.debrancher)
        self.lecteur = subprocess.Popen([sys.executable, ICI / 'mesures.py', '--journal', self.journal, 'lire', '--port', self.faux.port], stdout=subprocess.PIPE, text=True)
        self.addCleanup(self.arreter)

    def arreter(self):
        if self.lecteur.poll() is None:
            self.lecteur.send_signal(2)
            self.sortie = self.lecteur.communicate(timeout=10)[0]
        self.lecteur.stdout.close()

    def derniere(self, *options):
        r = subprocess.run([sys.executable, ICI / 'mesures.py', '--journal', self.journal, 'derniere', *options], capture_output=True, text=True, timeout=30)
        return r.returncode, r.stdout + r.stderr

    def attendre(self, code, *options, delai=12):
        fin = time.monotonic() + delai
        while True:
            r = self.derniere(*options)
            if r[0] == code: return r[1]
            self.assertLess(time.monotonic(), fin, f'code {code} attendu, dernier résultat : {r}')
            time.sleep(0.2)

    def test_mesure_et_limites(self):
        self.assertIn('3,300 V   tension continue', self.attendre(0))
        self.assertIn('Conforme', self.derniere('--fonction', 'tension', '--min', '3.2', '--max', '3.4')[1])
        code, texte = self.derniere('--fonction', 'tension', '--min', '4.75')
        self.assertEqual(code, 1)
        self.assertIn('S\'arrêter', texte)
        self.assertEqual(self.derniere('--fonction', 'courant')[0], 8)
        self.assertEqual(self.derniere('--min', '3')[0], 2)

    def test_debranche_muet_hors_gamme(self):
        self.attendre(0)
        self.faux.fonction, self.faux.valeur = 'RES', '1.000000E+09'
        self.assertIn('NON validé', self.attendre(3, '--fonction', 'resistance', '--min', '50'))
        self.faux.muet = True
        self.assertIn('sans réponse', self.attendre(5))
        self.faux.muet, self.faux.valeur = False, 1000.0
        self.assertIn('1,000 kΩ', self.attendre(0))      # il reprend seul
        self.faux.debrancher()
        self.assertIn('introuvable', self.attendre(4))

    def test_pointes_posees_apres_la_commande(self):
        self.faux.fonction, self.faux.valeur = 'RES', '1.000000E+09'
        self.attendre(3)
        pose = threading.Timer(4, setattr, (self.faux, 'valeur', 1200.0))
        pose.start()
        self.addCleanup(pose.join)
        code, texte = self.derniere('--fonction', 'resistance', '--min', '50', '--attendre', '15')
        self.assertEqual((code, 'Conforme' in texte), (0, True), texte)
        self.assertEqual(self.faux.recu.count('*IDN?'), 1)       # pas de reconnexion

    def test_instable(self):
        self.attendre(0)
        self.faux.bruit = 0.3
        time.sleep(3)
        code, texte = self.derniere()
        self.assertEqual(code, 6)
        self.assertIn('entre 3,000 V et 3,600 V', texte)

    def test_attendre_les_pointes(self):
        self.faux.valeur = 0.001                         # pointes en l'air
        self.attendre(0)
        threading.Timer(2, lambda: setattr(self.faux, 'valeur', 5.02)).start()
        code, texte = self.derniere('--attendre', '15', '--fonction', 'tension', '--min', '4.75', '--max', '5.25')
        self.assertEqual(code, 0, texte)
        self.assertIn('5,020 V', texte)
        self.faux.valeur = 0.001
        time.sleep(3)
        self.assertEqual(self.derniere('--attendre', '3')[0], 9)

    def test_arret(self):
        self.attendre(0)
        self.arreter()
        self.assertEqual(self.derniere()[0], 7)
        self.assertRegex(self.sortie, r'\d\d:\d\d:\d\d +3,300 V +tension continue')

    def test_lecture_seule_et_numero_de_serie(self):
        self.attendre(0)
        self.assertEqual(set(self.faux.recu), {'SYST:LOC', '*IDN?', 'FUNC1?', 'MEAS1?'})
        self.assertNotIn('00000000', ''.join(f.read_text() for f in self.journal.glob('*')))


class Detail(unittest.TestCase):
    def lignes(self, valeurs, **k):
        return [dict(dict(t=i * 0.25, heure='12:00:00', etat='ok', fonction='tension continue', unite='V', valeur=v), **k) for i, v in enumerate(valeurs)]

    def test_continuite_reponse_inconnue(self):
        m = mesures.Multimetre.__new__(mesures.Multimetre)
        for brut in ('ERROR', 'NaN', 'Inf', '-Inf', 'OL', '', '1.000000E+09'):
            with self.subTest(brut=brut):
                m.demander = lambda cmd: 'CONT' if cmd == 'FUNC1?' else brut
                x = self.lignes([None] * 9, **m.mesurer())
                self.assertEqual(mesures.juger(x, 2)[0], 3)      # jamais 0, donc jamais « Conforme »

    def test_sans_valeur(self):
        x = self.lignes([None] * 9, etat='invalide', fonction='continuité')
        self.assertEqual(mesures.juger(x[:1], 0)[0], 6)
        self.assertEqual(mesures.juger(x[:4], 0.75)[0], 6)
        self.assertEqual(mesures.juger(x, 2)[0], 3)
        x[3]['etat'] = 'ok'
        self.assertEqual(mesures.juger(x, 2)[0], 6)

    def test_ecriture(self):
        for v, u, attendu in ((3.2984, 'V', '3,298 V'), (182e-6, 'A', '182,0 µA'), (0, 'V', '0,0 V'), (-3.7, 'V', '-3,700 V'), (47e3, 'Ω', '47,00 kΩ'), (0.5, 'Ω', '500,0 mΩ')):
            self.assertEqual(mesures.ecrire(v, u), attendu)

    def test_ancienne_mesure_refusee(self):
        x = self.lignes([5.0] * 12)
        self.assertEqual(mesures.juger(x, x[-1]['t'] + 1)[0], 0)
        self.assertEqual(mesures.juger(x, x[-1]['t'] + 10)[0], 7)

    def test_changement_de_point(self):
        """Juste après un déplacement des pointes, l'ancienne valeur ne doit pas ressortir."""
        x = self.lignes([5.0] * 12 + [3.3] * 2)
        self.assertEqual(mesures.juger(x, x[-1]['t'])[0], 6)

    def test_fonction_tournee_pendant_la_lecture(self):
        f = Faux()
        self.addCleanup(f.debrancher)
        m = mesures.Multimetre(f.port)
        self.addCleanup(m.fermer)
        reponses = iter(('"VOLT"', '5.0', '"CURR"'))
        f.repondre = lambda c: next(reponses)
        self.assertIsNone(m.mesurer())

    def test_autre_appareil(self):
        f = Faux()
        self.addCleanup(f.debrancher)
        f.repondre = lambda c: 'autre chose'
        with self.assertRaises(mesures.Muet): mesures.Multimetre(f.port)

    def test_journal_ignore_par_git(self):
        r = subprocess.run(['git', 'check-ignore', '-q', 'outils/mesures/journal/2027-01-01.jsonl'], cwd=ICI.parents[1])
        self.assertEqual(r.returncode, 0)

    def test_commandes_du_guide(self):
        """Chaque commande écrite dans le guide doit être acceptée."""
        commandes = set(re.findall(r'mesures\.py (derniere[^`\n]*)', (ICI / 'README.md').read_text()))
        self.assertGreater(len(commandes), 2)
        for c in commandes:
            with tempfile.TemporaryDirectory() as d:
                c = re.sub(r'--attendre \d+', '--attendre 0', c)
                r = subprocess.run([sys.executable, ICI / 'mesures.py', '--journal', d, *c.split()], capture_output=True, text=True)
                self.assertEqual(r.returncode, 7, c + r.stderr)


if __name__ == '__main__':
    unittest.main()
