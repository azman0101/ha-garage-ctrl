"""Monte la vidéo du boîtier : images de rendus_boitier.py, voix de voix/boitier, textes ci-dessous.

    python3 voix.py --dossier ../voix/boitier && python3 boitier.py <images>

Écrit media/boitier.mp4, .webp (affiche) et .json (chapitres et phrases, lus par la page)."""
import json
import math
import subprocess as sp
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

from atelier import GOLD, INK, MEDIA, MINT, WHITE, bloc, police

VOIX = MEDIA.parent/'voix'/'boitier'
IPS, ATTENTE = 12, .5
FORMES = ('actuel', 'galet', 'bloc', 'technique')
# Scène, chapitre, titre à l'écran, lignes : (rang de la phrase qui les fait apparaître, texte). « ! » : réserve ou mise en garde.
SCENES = [
    ('intro', 'Les quatre formes', 'Quel boîtier\xa0?', [(1, 'Même intérieur, même carte, même batterie.'), (2, '!Rien n’est imprimé ni mesuré : calcul et simulation.')]),
    ('interieur', 'Trois pièces', 'Trois pièces', [(1, '1. Fond : batterie et prise USB'), (2, '2. Plateau : carte fixée par 4 vis et écrous M2.5 en nylon'), (3, '3. Couvercle : emboîté')]),
    ('contraintes', 'Pourquoi cette bosse', 'Ce qui fixe la forme', [(1, 'Batterie : 1 mm de jeu de chaque côté, 1,5 mm au-dessus'), (2, 'Antennes : plastique à 5 mm du cuivre, sauf aux appuis'), (3, 'Bosse : 15 mm pour la fiche et ses fils'), (3, '!Longueur des fils : à valider par un essai')]),
    ('actuel', 'Forme 1 : la référence', 'La référence', [(0, '114 × 74,5 × 28 mm'), (1, 'Plastique : 58 cm³'), (2, 'Bosse visible'), (3, '!Appui fort au milieu : il peut enfoncer BOOT et commander la porte 1')]),
    ('galet', 'Forme 2 : le galet', 'Le galet', [(0, '118 × 74,5 × 29 mm'), (1, 'Bosse cachée, une seule teinte claire'), (2, 'Renfoncement USB'), (4, 'Plastique : 83 cm³')]),
    ('bloc', 'Forme 3 : le bloc', 'Le bloc', [(0, '114 × 74,5 × 28 mm'), (1, 'Deux teintes, joint creux'), (2, 'Bosse cachée, renfoncement USB'), (3, 'Plastique : 70 cm³'), (3, '!Appui fort au milieu : il peut enfoncer BOOT et commander la porte 1')]),
    ('technique', 'Forme 4 : le technique', 'Le technique', [(0, '114 × 75,3 × 28 mm'), (1, 'Nervures et rainures'), (1, 'Plastique : 58 cm³'), (2, 'Bosse visible'), (2, '!Appui fort au milieu : il peut enfoncer BOOT et commander la porte 1')]),
    ('matiere', 'Quel plastique', 'PETG, couvercle clair', None),
    ('imprimer', 'Imprimer', 'Imprimer', [(0, 'D’abord gabarit.stl'), (1, 'Y poser la carte assemblée'), (2, '4 périmètres, remplissage 100\xa0%, sans support'), (3, 'Ventilation forte au-dessus de l’USB'), (3, 'Fichiers des quatre formes : lien sous la vidéo')]),
    ('monter', 'Monter', 'Monter', [(0, '1. Batterie, fils vers la poche'), (1, '2. Carte vissée, tenue au-dessus'), (2, '3. Polarité, puis fiche dans J2'), (3, '4. Descendre la carte'), (4, '5. Couvercle bien droit'), (5, '6. Appuyer sur les bords : environ 10 kg, à deux mains'), (0, '!Fils dessinés pour illustrer')]),
    ('patins', 'Coller les patins', 'Coller les patins', [(1, '4 patins de 10 mm, épaisseur 2 à 3 mm'), (1, 'Creux prévus : galet, bloc, technique'), (2, 'Référence : fond plat')]),
    ('utiliser', 'Utiliser', 'Utiliser', [(1, '1 appui : porte 1'), (1, '2 appuis : porte 2'), (2, 'Tenir 2 s : état'), (3, 'Trou RESET : redémarrer'), (4, 'USB : recharger')]),
    ('ouvrir', 'Ouvrir', 'Ouvrir', [(0, '1. Débrancher l’USB'), (1, '2. Lame plate dans l’encoche'), (2, '3. L’autre côté, puis tout droit'), (2, '!En ASA, ouvrir rarement : les crochets sont plus fragiles')]),
    ('choisir', 'Choisir', 'Lequel choisir\xa0?', [(1, 'Galet : conseillé'), (2, 'Bloc : deux couleurs'), (3, 'Technique : cache les défauts'), (4, 'Référence : au plus simple'), (5, '!Essayer d’abord la carte et les fils réels')]),
]
GESTES = [(0, 3), (3, 5.5), (5.5, 8), (8, 11), (11, 13.5), (13.5, 15.9)]      # secondes de l'animation, une plage par phrase de « monter »
OUVERTURE = [(15.9, 16.1), (16.1, 17.9), (17.9, 19.9)]                       # et de « ouvrir »
REPERES = {1: ('BOOT', 46), 2: ('D2', 30), 3: ('RESET', 24), 4: ('USB', 62)}  # élément entouré, par phrase de « utiliser »
MOTS_MATIERE = [(1, 'PETG : solide entre ses couches, facile à imprimer'), (2, 'Ni carbone, ni métal'), (3, 'Couvercle blanc ou gris clair'), (3, 'Couvercle foncé : ajouter les guides de lumière')]
MATIERES = [('', 'PLA', 'PETG', 'ASA'), ('Entre couches', '17 MPa', '18 MPa', '11 MPa'), ('Se déforme à', '55 °C', '68 °C', '93 °C'), ('Impression', 'Facile', 'Facile', 'Difficile'), ('Verdict', 'Non', 'Oui', 'Si chaleur')]


@lru_cache(64)
def image(f, taille=(840, 720)):
    return Image.open(f).convert('RGB').resize(taille, Image.Resampling.LANCZOS)


def suite(plages, bornes, t):
    """Instant de l'animation : chaque phrase joue sa plage à vitesse réelle, puis attend la suivante."""
    k = max(i for i, b in enumerate(bornes) if t >= b or i == 0)
    a, b = plages[k]
    return min(b, a+max(0, t-bornes[k]))


def cadre_rond(d, x, y, r, u):
    for c, e in ((INK, 9), (GOLD, 5)):
        d.arc((x-r, y-r, x+r, y+r), -90, -90+int(360*min(1, u/.6)), c, e)


def decor(nom, t, bornes, D):
    """Partie gauche, 840 × 720."""
    k = max(i for i, b in enumerate(bornes) if t >= b or i == 0)
    i = int(t*IPS)
    if nom in ('intro', 'choisir'):
        im = Image.new('RGB', (840, 720), INK); d = ImageDraw.Draw(im)
        actif = {1: 'galet', 2: 'bloc', 3: 'technique', 4: 'actuel'}.get(k) if nom == 'choisir' else None
        for j, f in enumerate(FORMES):
            x, y = (j % 2)*421, (j//2)*361
            im.paste(image(f'{D}/{f}/0059.jpg', (419, 359)), (x, y))
            d.text((x+20, y+18), dict(actuel='Référence', galet='Galet', bloc='Bloc', technique='Technique')[f], INK, police(26, 650))
            if f == actif: d.rectangle((x+3, y+3, x+415, y+355), outline=INK, width=12); d.rectangle((x+5, y+5, x+413, y+353), outline=GOLD, width=7)
        return im
    if nom in FORMES:
        return image(f'{D}/{nom}/{min(59, i):04d}.jpg')
    if nom == 'interieur':
        return image(f'{D}/interieur/{min(47, max(0, i-12)):04d}.jpg')
    if nom == 'matiere':
        im = Image.new('RGB', (840, 720), '#143c3c'); d = ImageDraw.Draw(im)
        for j, ligne in enumerate(MATIERES):
            y = 150+j*96
            if j: d.line((40, y-30, 800, y-30), '#42605b', 2)
            for c, mot in enumerate(ligne):
                d.text((40 if not c else 330+(c-1)*165, y), mot, MINT if not c else GOLD if c == 2 else WHITE, police(25, 650 if c == 2 or not j else 450), 'lt')
        d.rounded_rectangle((477, 120, 640, 625), 12, outline=GOLD, width=4)
        d.text((40, 655), 'Fiches Prusament. Une autre marque donne d’autres valeurs.', MINT, police(20, 450))
        return im
    if nom == 'imprimer':
        return image(f'{D}/{"gabarit" if t < bornes[2] else "pieces"}.jpg')
    if nom in ('monter', 'ouvrir'):
        return image(f'{D}/montage/{round(suite(GESTES if nom == "monter" else OUVERTURE, bornes, t)*IPS):04d}.jpg')
    im = image(f'{D}/'+{'contraintes': 'ouvert' if nom == 'contraintes' and t >= bornes[3] else 'coupe', 'patins': 'dessous', 'utiliser': 'dessus'}[nom]+'.jpg').copy()
    d = ImageDraw.Draw(im)
    if nom == 'contraintes' and k >= 3: cadre_rond(d, *BOSSE, 74, t-bornes[3])
    if nom == 'utiliser' and k in REPERES:
        x, y = json.loads(Path(f'{D}/reperes.json').read_text())[REPERES[k][0]]; cadre_rond(d, x, y, REPERES[k][1], t-bornes[k])
    return im


BOSSE = (428, 488)


def plan(s, t, duree, bornes, D):
    nom, _, titre, lignes = SCENES[s]
    im = Image.new('RGB', (1280, 720), INK); d = ImageDraw.Draw(im)
    im.paste(decor(nom, t, bornes, D), (0, 0))
    d.text((872, 36), 'BOÎTIER  /  IMAGES DE SYNTHÈSE' if nom != 'matiere' else 'BOÎTIER  /  MATIÈRE', MINT, police(19, 600), 'lt')
    y = bloc(d, 872, 84, 380, titre, 38, GOLD, 650)+34
    lignes = lignes or MOTS_MATIERE
    k = max(i for i, b in enumerate(bornes) if t >= b or i == 0)
    notes = [x[1:] for r, x in lignes if x[0] == '!' and r <= k]
    for r, x in lignes:
        if x[0] == '!' or r > k: continue
        y = bloc(d, 872, y, 380, x, 27, WHITE, 600 if r == k else 420)+22
    for x in notes: y = bloc(d, 872, y+8, 380, x, 24, MINT, 500)+16
    assert y < 672, (titre, y)
    pas = 380/len(SCENES)
    for j in range(len(SCENES)):
        x = 872+j*pas
        d.rectangle((x, 688, x+pas-5, 694), '#42605b')
        if j <= s: d.rectangle((x, 688, x+(pas-5)*(1 if j < s else min(1, t/duree)), 694), GOLD)
    return im


def voix(dossier=VOIX):
    T = json.loads((dossier/'timings.json').read_text())
    if [x['scene'] for x in T] != [s[0] for s in SCENES]: raise ValueError('scènes de la voix et de la vidéo différentes')
    for x, s in zip(T, SCENES):
        rang = max(r for r, _ in s[3] or MOTS_MATIERE)
        if rang >= len(x['phrases']): raise ValueError(f'{s[0]} : phrase {rang} absente')
    for nom, n in (('monter', len(GESTES)), ('ouvrir', len(OUVERTURE)), ('utiliser', 1+max(REPERES))):
        if len(next(x for x in T if x['scene'] == nom)['phrases']) != n: raise ValueError(f'{nom} : {n} phrases attendues')
    return T


def monter(D, sortie=MEDIA/'boitier.mp4'):
    T = voix(); secs = [math.ceil((ATTENTE+x['duree'])*IPS)/IPS for x in T]; infos = {'duree': round(sum(secs), 2), 'reperes': [], 'phrases': []}
    fmt = 'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono'
    F = [f'[{i+1}:a]{fmt},volume={x["gain"]}dB,adelay={int(ATTENTE*1000)},apad,atrim=end={s},asetpts=PTS-STARTPTS[s{i}]' for i, (x, s) in enumerate(zip(T, secs))]
    F += [''.join(f'[s{i}]' for i in range(len(T)))+f'concat=n={len(T)}:v=0:a=1,loudnorm=I=-16:TP=-1.5,{fmt}[a]']
    with tempfile.TemporaryDirectory(dir=MEDIA) as tmp:
        f = f'{tmp}/b.mp4'
        cmd = ['ffmpeg', '-loglevel', 'error', '-f', 'rawvideo', '-s', '1280x720', '-pix_fmt', 'rgb24', '-r', str(IPS), '-i', '-', *[a for x in T for a in ('-i', str(VOIX/(x['scene']+'.wav')))],
               '-filter_complex', ';'.join(F), '-map', '0:v', '-map', '[a]', '-c:a', 'aac', '-b:a', '128k', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-g', '48', '-pix_fmt', 'yuv420p',
               '-movflags', '+faststart', '-map_metadata', '-1', '-t', str(sum(secs)), f]
        with sp.Popen(cmd, stdin=sp.PIPE) as ff:
            t0 = 0
            for s, (x, sec) in enumerate(zip(T, secs)):
                bornes = [0]+[ATTENTE+d for d, _ in x['phrases'][1:]]
                infos['reperes'].append([round(t0, 3), SCENES[s][1]]); infos['phrases'] += [[round(t0+ATTENTE+d, 2), p] for d, p in x['phrases']]
                for k in range(round(sec*IPS)):
                    im = plan(s, k/IPS, sec, bornes, D); ff.stdin.write(im.tobytes())
                    if not s and k == round(sec*IPS)-1: im.save(MEDIA/'boitier.webp', quality=82, method=6)
                t0 += sec
        if ff.returncode: raise RuntimeError('échec du montage')
        Path(f).replace(sortie)
    infos['ecran'] = [x.lstrip('!') for s in SCENES for _, x in s[3] or MOTS_MATIERE]+[' '.join(x) for x in MATIERES]
    sortie.with_suffix('.json').write_text(json.dumps(infos, ensure_ascii=False, indent=1)+'\n')


if __name__ == '__main__':
    if len(sys.argv) == 5 and sys.argv[2] == '--image':                       # boitier.py images --image scene:seconde sortie.png
        n, t = sys.argv[3].split(':'); s = [x[0] for x in SCENES].index(n); x = voix()[s]
        plan(s, float(t), ATTENTE+x['duree'], [0]+[ATTENTE+d for d, _ in x['phrases'][1:]], sys.argv[1]).save(sys.argv[4])
    else: monter(sys.argv[1])
