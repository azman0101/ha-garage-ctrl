"""Insère le schéma B.1 après les cinq rendus historiques du film court."""
import json
import subprocess as sp
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from atelier import MEDIA, FPS, GOLD, WHITE, INK, MINT, police

TITRE = 'Révision B → B.1'
DUREE = 18
CARTONS = [
    (0, 'Sous U1, la révision B laisse 0,40 mm entre les trous. Il faut au moins 0,45 mm.'),
    (6, 'En B.1, on écarte chaque trou extérieur de 0,10 mm. Le jeu passe à 0,50 mm.'),
    (12, 'Vérifie « rev B.1 » au dos et le K côté cathode de D1 et D2. Teste le 3,3 V avant de souder U1.'),
]


def schema(t):
    im = Image.new('RGB', (1280, 720), INK)
    d = ImageDraw.Draw(im)

    def texte(x, y, ligne, taille, couleur=WHITE, ancre='lm'):
        d.text((x, y), ligne, couleur, police(taille, 600), ancre)

    texte(48, 54, 'HISTORIQUE   /   1er JANVIER 2027', 23, MINT)
    texte(1230, 54, '325b8db', 23, MINT, 'rm')
    d.line((48, 94, 1232, 94), '#42605b', 2)
    texte(48, 153, 'De la B à la B.1', 49)
    if t < 12:
        texte(1232, 154, 'Masse sous U1   /   perçages Ø 0,50 mm', 24, GOLD, 'rm')
        # 160 px/mm. Même centre, diamètre et échelle dans les deux vues.
        for cx, nom, avance in [(334, 'B', 0), (946, 'B.1', min(1, max(0, t-6)))]:
            if nom == 'B.1' and t < 6:
                texte(cx, 326, 'Minimum fabricant', 30, MINT, 'mm')
                texte(cx, 402, '0,45 mm', 60, WHITE, 'mm')
                continue
            pas = 144 + round(16*avance)
            couleur = MINT if nom == 'B.1' else '#ffad91'
            texte(cx, 238, 'Révision '+nom, 28, couleur, 'mm')
            for x in (cx-pas, cx, cx+pas):
                for r, c in [(72, GOLD), (40, INK)]:
                    d.ellipse((x-r, 352-r, x+r, 352+r), fill=c)
            x1, x2 = cx+40, cx+pas-40
            d.line([(x1, 434), (x1, 457), (x2, 457), (x2, 434)], couleur, 4)
            texte((x1+x2)//2, 496, f'{(pas-80)/160:.2f} mm'.replace('.', ','), 32, couleur, 'mm')
        message = ('L’écart entre les bords est trop faible.' if t < 6 else
                   'Chaque trou extérieur se décale de 0,10 mm. Le centre reste fixe.')
        texte(640, 577, message, 28, WHITE, 'mm')
    else:
        for i, (repere, action) in enumerate([
            ('rev B.1', 'Vérifie la révision au dos avant la commande.'),
            ('K', 'Repère la cathode des LED D1 et D2.'),
            ('3,3 V', 'Teste l’alimentation avant de souder U1.'),
        ]):
            y = 265 + 119*i
            d.rounded_rectangle((50, y-43, 252, y+43), 15, GOLD)
            texte(151, y, repere, 35, INK, 'mm')
            texte(288, y, action, 32)
        texte(50, 593, 'Même circuit, mêmes composants, même antenne.', 27, MINT)
    d.rectangle((0, 712, round(1280*t/DUREE), 719), GOLD)
    return im


def inserer(film):
    meta = film.with_suffix('.json')
    infos = json.loads(meta.read_text())
    reperes = dict((nom, t) for t, nom in infos['reperes'])
    if TITRE in reperes or 'atelier' in infos:
        raise ValueError('Repartir du film court avant insertion de la B.1')
    limite = reperes['Le reste du projet']
    # Le repère visuel est arrondi au dixième. Couper au début de la phrase.
    phrases = infos.get('phrases', [])
    debut = min((t for t, _ in phrases), key=lambda t: abs(t-limite)) if phrases else limite
    assert abs(debut-limite) < .11
    cadre = round(debut*FPS)
    with tempfile.TemporaryDirectory(dir=film.parent) as tmp:
        sortie = Path(tmp)/'revision.mp4'
        filtres = [f'[0:v]trim=end_frame={cadre},setpts=PTS-STARTPTS[a]',
                   f'[0:v]trim=start_frame={cadre},setpts=PTS-STARTPTS[b]',
                   '[1:v]fps=24,format=yuv420p[m]', '[a][m][b]concat=n=3:v=1:a=0[v]']
        son = []
        if phrases:
            filtres += [f'[0:a]atrim=end={debut},apad=pad_dur={DUREE}[c]',
                        f'[0:a]atrim=start={debut},asetpts=PTS-STARTPTS[d]',
                        '[c][d]concat=n=2:v=0:a=1[audio]']
            son = ['-map', '[audio]', '-c:a', 'aac', '-b:a', '128k']
        cmd = ['ffmpeg', '-loglevel', 'error', '-i', str(film), '-f', 'rawvideo',
               '-s', '1280x720', '-pix_fmt', 'rgb24', '-r', '12', '-i', '-',
               '-filter_complex', ';'.join(filtres), '-map', '[v]', *son,
               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-movflags',
               '+faststart', '-map_metadata', '-1', str(sortie)]
        with sp.Popen(cmd, stdin=sp.PIPE) as ff:
            for i in range(DUREE*12):
                ff.stdin.write(schema(i/12).tobytes())
        if ff.returncode:
            raise RuntimeError('Échec du montage B.1')
        sortie.replace(film)
    for ligne in infos['reperes'] + phrases:
        if ligne[0] >= debut:
            ligne[0] = round(ligne[0]+DUREE, 3)
    for ligne in infos['reperes']:
        if ligne[1] == 'Le reste du projet':
            ligne[0] = debut+DUREE
    infos['reperes'].append([debut, TITRE])
    infos['reperes'].sort()
    infos['cartons'] = [[debut+t, texte] for t, texte in CARTONS]
    infos['duree'] = round(infos['duree']+DUREE, 1)
    meta.write_text(json.dumps(infos, ensure_ascii=False, indent=2)+'\n')


if __name__ == '__main__':
    inserer(MEDIA/'timelapse.mp4')
