"""Liste d'achats : totaux exacts, chaque article relié à un usage, liens internes valides."""
import pathlib
import re
import unicodedata
import unittest

RACINE = pathlib.Path(__file__).resolve().parents[2]
ACHATS = RACINE / 'docs/achats/README.md'
TEXTE = ACHATS.read_text()


def euros(s): return round(float(s.replace(',', '.')) * 100)


def articles(titre):
    """Lignes d'achat de la section, avec leur total annoncé en centimes."""
    section = re.split(r'^#{2,3} ', TEXTE.split(titre, 1)[1], flags=re.M)[0]
    lignes = [[c.strip() for c in l.strip().strip('|').split('|')] for l in section.splitlines() if l.startswith('| ')]
    lignes = [l for l in lignes if len(l) == 7 and l[4].isdigit()]
    return lignes, euros(re.search(r'\*\*Total [^:]+: ([\d,]+) €\*\*', section)[1])


def ancres(fichier):
    vues, hors_code = {}, re.sub(r'^```.*?^```', '', fichier.read_text(), flags=re.M | re.S)
    for t in re.findall(r'^#{1,6} (.+)$', hors_code, re.M):
        a = ''.join(c for c in re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t).lower() if c in ' -_' or unicodedata.category(c)[0] in 'LNM').replace(' ', '-')
        n = vues.get(a, 0)
        vues[a] = n + 1
        yield a + (f'-{n}' if n else '')


class Achats(unittest.TestCase):
    PANIERS = ('## Panier 1', '## Panier 2', '## Panier 3')

    def test_totaux(self):
        recap = TEXTE.split('## Panier 1')[0]
        for titre in self.PANIERS:
            lignes, annonce = articles(titre)
            somme = 0
            for nom, pourquoi, _, usage, qte, prix, total in lignes:
                if prix == 'à vérifier':
                    self.assertEqual(total, '', nom)
                    continue
                self.assertEqual(int(qte) * euros(prix), euros(total), nom)
                somme += euros(total)
                if nom not in ('GoTronic', 'Jeulin') and euros(prix):
                    self.assertRegex(nom, r'\]\(https://', 'un prix vérifié doit avoir son lien')
            self.assertEqual(somme, annonce, titre)
            self.assertIn(f'{somme / 100:.2f} €'.replace('.', ','), recap, titre)

    def test_chaque_article_a_un_usage(self):
        for titre in self.PANIERS:
            for l in articles(titre)[0]:
                self.assertTrue(l[1], l[0])
                if l[0] not in ('GoTronic', 'Jeulin'): self.assertTrue(l[2] and l[3], f'autre choix et usage : {l[0]}')

    def test_chaque_essai_a_son_materiel(self):
        usages = ' '.join(l[3] for titre in self.PANIERS for l in articles(titre)[0])
        for f in sorted((RACINE / 'docs/essais').glob('[1-5]-*.md')): self.assertIn(f.name, usages)

    def test_port_gotronic(self):
        """Offert dès 120 €, 5,90 € en dessous."""
        for titre in ('## Panier 1', '## Panier 2'):
            lignes = articles(titre)[0]
            somme = sum(euros(l[6]) for l in lignes if 'gotronic.fr' in l[0] and l[6])
            port = next(euros(l[6]) for l in lignes if l[0] == 'GoTronic')
            self.assertEqual(port, 0 if somme >= 12000 else 590, titre)

    def test_liens_internes(self):
        for f in (ACHATS, RACINE / 'outils/mesures/README.md', RACINE / 'README.md'):
            for lien in re.findall(r'\]\(([^)\s]+)\)', f.read_text()):
                if re.match(r'https?:', lien): continue
                chemin, _, ancre = lien.partition('#')
                cible = (f.parent / chemin).resolve() if chemin else f
                self.assertTrue(cible.exists(), f'{f.name} : {lien}')
                if ancre: self.assertIn(ancre, list(ancres(cible)), f'{f.name} : {lien}')


if __name__ == '__main__':
    unittest.main()
