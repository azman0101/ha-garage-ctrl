"""La Rev D est la seule carte suivie. Echoue si un texte actif parle de l'ancienne carte hors des endroits prevus,
ou invite a la commander. Seuls les dossiers archive-batterie/ sont libres."""
import pathlib, re, subprocess, unittest

R = pathlib.Path(__file__).parents[2]
TEXTE = {'.md', '.py', '.yaml', '.yml', '.json', '.html', '.h', '.js', '.sh', '.cir', '.kicad_sch', '.csv'}
ANCIENNE = re.compile(r'\bB\.1\b|ESP32-H2|\bLiPo\b')
# Origine de la partie radio, regle de nommage, historique des revisions
PERMIS = ('CLAUDE.md', 'README.md', 'hardware/README.md', 'hardware/usb/', 'docs/presentation/', 'docs/training/', 'firmware/gateway/README.md')
COMMANDE = re.compile(r'command|envoy|fabriqu|achet', re.I)
NON = re.compile(r"ne pas|ne l[ea]|n'est pas|jamais|aucun|rien|archiv|rejet", re.I)


def fautes(chemin, texte):
    """Une faute par ligne : (numero, raison)."""
    for n, l in enumerate(texte.splitlines(), 1):
        if re.search(r'\bUSB-1\b', l):
            yield n, 'nom abandonne : ecrire « Rev D »'
        if ANCIENNE.search(l) and not chemin.startswith(PERMIS):
            yield n, "ancienne carte citee hors de l'archive"
        for phrase in re.split(r'(?<=[.!?])\s+(?=[A-ZÀ-Ý«*<])', l) if re.search(r'\bB\.1\b', l) else ():
            if re.search(r'\bB\.1\b', phrase) and COMMANDE.search(phrase) and not NON.search(phrase):
                yield n, "invite a commander l'ancienne carte"


class Revision(unittest.TestCase):
    def fichiers(self):
        l = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard'], cwd=R, capture_output=True, text=True, check=True).stdout.split('\n')
        return [f for f in l if f and (R/f).is_file()]

    def test_textes_actifs(self):
        vus = [f for f in self.fichiers() if pathlib.Path(f).suffix in TEXTE and 'archive-batterie/' not in f and f != 'scripts/tests/test_revision.py']
        self.assertGreater(len(vus), 50)
        mal = [f'{f}:{n} {r}' for f in vus for n, r in fautes(f, (R/f).read_text(encoding='utf-8'))]
        self.assertEqual(mal, [], '\n'.join(mal))

    def test_archive_signalee(self):
        docs = [f for f in self.fichiers() if 'archive-batterie/' in f and f.endswith('.md') and '/test/' not in f and f.startswith(('hardware/archive-batterie/docs/', 'docs/', 'hardware/archive-batterie/README', 'firmware/archive-batterie/README'))]
        self.assertGreater(len(docs), 8)
        for f in docs:
            with self.subTest(f):
                self.assertRegex('\n'.join((R/f).read_text(encoding='utf-8').splitlines()[:6]), r'(?i)ne pas commander')

    def test_nom_de_la_carte(self):
        self.assertIn('(rev "D")', (R/'hardware/usb/garage-gateway-usb.kicad_sch').read_text(encoding='utf-8'))
        for f in ('README.md', 'hardware/usb/README.md', 'docs/presentation/index.html'):
            with self.subTest(f):
                self.assertIn('Rev D', (R/f).read_text(encoding='utf-8'))

    def test_le_controle_voit_les_fautes(self):
        for f, l in (('docs/essais/1-montage.md', 'Comme sur la B.1.'), ('README.md', 'Commande la B.1 chez le fabricant.'), ('README.md', 'La carte USB-1.'), ('docs/achats/README.md', 'Un module ESP32-H2.')):
            with self.subTest(l):
                self.assertTrue(list(fautes(f, l)))
        self.assertFalse(list(fautes('README.md', 'La B.1 est archivée, à ne pas commander.')))


if __name__ == '__main__':
    unittest.main()
