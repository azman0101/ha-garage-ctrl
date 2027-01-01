"""Insère l'atelier illustré avant le carton final du film monté par timelapse.py.
Si sa voix off existe (voix.py --dossier voix/atelier), chaque séquence dure au moins le temps de sa scène.
Sans elle, demander l'atelier muet avec --muet : timings.json est versionné, son absence ne suffit pas à le savoir."""
import json
import math
import subprocess as sp
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

MEDIA = Path(__file__).resolve().parents[1] / 'media'
VOIX = MEDIA.parent / 'voix' / 'atelier'
FPS = 24
ATTENTE = .5   # silence avant chaque scène : la pause facultative ne coupe pas le premier mot
INK = '#092727'
GOLD = '#ffcb62'
MINT = '#95e3c9'
WHITE = '#f6faf8'
# Étape du niveau 6, secondes, vue Blender, titre, geste, contrôle, repère sur la vue (350 × 230).
PLANS = [
    (1, 8, 'recue', 'Préparer le poste',
     'Débranche la batterie et l’USB. Immobilise la carte et inspecte les deux faces à la loupe.',
     'Lunettes, extraction des fumées et support de fer. Entraîne-toi sur une carte de rebut.', None),
    (2, 7, 'j2_poser', 'Orienter J2',
     'Insère les deux pattes par le dessus. L’ouverture de la prise doit regarder le bord de la carte.',
     'Plaque le connecteur contre le circuit. La batterie reste débranchée.', (165, 150, 26)),
    (2, 8, 'j2_dos', 'Souder J2 au dos',
     'Chauffe la première patte avec son anneau de cuivre. Apporte un peu d’étain et laisse refroidir.',
     'Contrôle la position de J2 avant de souder la seconde patte. Les deux joints doivent rester séparés.', (177, 108, 38)),
    (3, 9, 'courts', 'Contrôler sans U1',
     'Sans U1, hors tension, multimètre en mode continuité. Teste chaque alimentation (USB, batterie, 3,3\xa0V) contre la masse, puis chacune contre les autres.',
     'Sur C4 : une pointe sur la ligne 3,3\xa0V, l’autre sur la masse. Un bip bref est normal. S’il dure, cherche le court-circuit avant de brancher.', (162, 134, 30)),
    (4, 9, 'labo', 'Essai sans U1',
     'Sans USB ni batterie, règle 3,7\xa0V, limite à 50\xa0mA. Relie son fil rouge au + de J2, puis allume.',
     'Sur C4, attends 3,2 à 3,4 V. Si la tension sort de cette plage, si la limite est atteinte ou si ça chauffe, coupe et ne soude pas U1.', None),
    (5, 8, 'u1_aligner', 'Aligner U1',
     'Dépose un peu de flux. Pose le module avec son antenne vers le bord droit de la carte.',
     'Regarde de dessus. Sur les trois côtés, centre chaque demi-trou sur sa pastille.', (175, 115, 33)),
    (6, 8, 'u1_coins', 'Fixer deux coins',
     'Tiens le module avec une pince. Soude un premier coin, puis le coin opposé.',
     'Vérifie les trois rangées avant de continuer. Si le module a bougé, reprends le point.', (121, 119, 26)),
    (7, 12, None, 'Le geste au ralenti',
     'Pose la panne, la pointe du fer, contre le contact et la pastille de cuivre en même temps.',
     'La durée du schéma est illustrative. Évite de maintenir le fer sur la carte.', None),
    (7, 7, 'u1_bords', 'Souder les bords',
     'Répète le geste contact par contact. Alterne les côtés pour laisser refroidir le module.',
     'L’étain relie le demi-trou à sa pastille sans toucher la pastille voisine.', (160, 125, 25)),
    (7, 8, 'u1_pont', 'Repérer un pont',
     'Ici, l’étain relie deux contacts voisins. Enlève le surplus avec du flux et une tresse à dessouder, un ruban de cuivre qui aspire l’étain chaud.',
     'Retire ensemble la tresse et le fer. Vérifie à la loupe que les contacts sont séparés.', (179, 126, 28)),
    (8, 9, 'u1_dos', 'La masse sous U1',
     'Retourne la carte. Les trois trous métallisés donnent accès à la pastille centrale du module.',
     'Chauffe et apporte un peu d’étain par le dos. Un trou rempli ne prouve pas que le joint caché est bon.', (176, 118, 26)),
    (9, 9, 'batterie', 'Vérifier la polarité',
     'Retire la source de laboratoire. Mesure la tension de la LiPo protégée sans court-circuiter sa fiche.',
     'Compare le + mesuré au + de J2 avant de brancher. La couleur des fils ne garantit pas la polarité.', (178, 82, 42)),
]
# La voix existante se termine avant les contrôles ajoutés en B.1.
PAUSES = {
    'labo': ('Avant de poser U1', 'Si la mesure est bonne, coupe et débranche la source.',
             'Attends moins de 0,1 V sur C4 avant de souder U1.'),
    'u1_dos': ('Après la soudure', 'Hors tension, refais le test de continuité. Si le bip persiste, arrête.',
               'Sans USB ni batterie, refais l’essai sur J2 à 3,7 V avec une limite de 200 mA. Contrôle le 3,3 V sur C4.'),
}
LECTURE = 9

GESTES = [
    next(p[4] for p in PLANS if p[2] is None),
    'Présente le fil d’étain à la jonction chaude. L’étain doit mouiller les deux surfaces.',
    'Retire d’abord le fil d’étain. Une petite quantité suffit pour former le joint.',
    'Éloigne le fer et laisse le joint refroidir sans bouger le module.',
]


def voix(muet=False, dossier=VOIX):
    """[(wav, durée parlée, phrases)] par séquence, ou [] pour un atelier muet. Un jeu incomplet est une erreur."""
    if muet:
        return []
    if not (dossier/'timings.json').exists():
        raise ValueError('Voix de l’atelier absente : lancer voix.py --dossier voix/atelier, ou demander --muet')
    scenes = json.loads((dossier/'timings.json').read_text())
    if [s['scene'] for s in scenes] != [p[2] or 'geste' for p in PLANS]:
        raise ValueError('Scènes de la voix et séquences de l’atelier différentes')
    absents = [s['scene'] for s in scenes if not (dossier/(s['scene']+'.wav')).exists()]
    if absents:
        raise ValueError('Relancer voix.py --dossier voix/atelier, WAV absents : '+', '.join(absents))
    return [(dossier/(s['scene']+'.wav'), s['duree'], s['phrases']) for s in scenes]


def durees(parole):
    """Durée de chaque séquence, arrondie à l'image (12 par seconde)."""
    return [(LECTURE if p[2] in PAUSES else 0) + max(p[1], math.ceil((ATTENTE+parole[i][1])*12)/12 if parole else 0) for i, p in enumerate(PLANS)]


def temps_du_geste(t, bornes):
    """Ramène t aux quatre temps de 3 s du schéma, chacun calé sur sa phrase."""
    for k in range(4):
        if t < bornes[k+1]:
            return 3*k + 3*max(0, t-bornes[k])/(bornes[k+1]-bornes[k])
    return 11.99


@lru_cache(None)
def police(taille, graisse=500):
    f = ImageFont.truetype(str(MEDIA / 'lexend.woff2'), taille)
    f.set_variation_by_axes([graisse])
    return f


def bloc(d, x, y, largeur, texte, taille, couleur, graisse=500):
    f = police(taille, graisse)
    ligne = ''
    for mot in texte.split(' '):
        suite = (ligne + ' ' + mot).strip()
        if d.textlength(suite, font=f) > largeur:
            d.text((x, y), ligne, couleur, f, 'lt')
            ligne = mot
            y += taille + 9
        else:
            ligne = suite
    d.text((x, y), ligne, couleur, f, 'lt')
    return y + taille


def coupe(d, t):
    """Coupe de principe du contact latéral. La panne touche le cuivre et la métallisation."""
    def rampe(a, b):
        u = max(0, min(1, (t-a)/(b-a)))
        return u*u*(3-2*u)

    d.rounded_rectangle((36, 118, 804, 620), 14, '#143c3c')
    d.rectangle((76, 456, 764, 536), '#2c775c')
    d.rectangle((161, 433, 605, 456), '#e6a14e')
    d.rectangle((96, 235, 332, 432), '#3d555e')
    d.rectangle((332, 235, 355, 432), '#e6a14e')
    d.text((130, 270), 'Module U1', WHITE, police(26))
    d.text((130, 318), 'Contact', GOLD, police(24))
    d.line((243, 335, 342, 335), GOLD, 3)
    d.text((390, 472), 'Pastille de cuivre', WHITE, police(24))
    d.text((97, 550), 'Coupe de principe · au ralenti', MINT, police(23))
    r = 1-rampe(.4, 1.8)+rampe(9, 10.1)
    x, y = 357+int(145*r), 432-int(75*r)   # reste dans le cadre du schéma
    d.polygon([(x,y),(x+18,y-65),(x+68,y-108),(x+116,y-62),(x+59,y-18)], '#acbec3')
    d.line((x+87,y-85,x+195,y-181), '#748e98', 67)
    d.text((x+102,y-229), 'Fer', WHITE, police(25))
    u = rampe(4, 5.9)
    if u:
        d.polygon([(356,433),(356,433-int(74*u)),(356+int(14*u),433-int(35*u)),
                   (356+int(39*u),433-int(13*u)),(356+int(105*u),433)], '#dcedef')
    x = 396+int(217*(1-rampe(3,4.2)+rampe(6,7)))
    d.line((x,419-int((x-396)*.23),747,338), '#e1e9ed', 12)
    d.text((625,367),'Fil d’étain',WHITE,police(24))


def plan(i, t, photo, duree, bornes):
    etape, _, vue, titre, geste, controle, cible = PLANS[i]
    im = Image.new('RGB', (1280,720), INK)
    d = ImageDraw.Draw(im)
    d.text((36, 34), 'ATELIER  /  '+str(etape)+' SUR 9', GOLD, police(25,650))
    legende = 'IMAGE DE SYNTHÈSE' if vue else 'SCHÉMA ANIMÉ'
    if vue in ('courts', 'labo', 'j2_poser', 'j2_dos'):
        legende = 'ESSAI SANS U1  /  MODULE ILLUSTRÉ UNIQUEMENT'
    if vue in PAUSES and t >= duree-LECTURE:
        legende = 'CONTRÔLE  /  B.1'
    d.text((1244, 34), legende, MINT, police(23), 'ra')
    d.line((36, 90, 1244, 90), '#42605b', 2)
    if vue in PAUSES and t >= duree-LECTURE:
        titre, geste, controle = PAUSES[vue]
        d.rounded_rectangle((36,118,804,622), 20, '#113f3c')
        d.text((420,230), 'C4  /  HORS TENSION' if vue == 'labo' else 'J2  /  AVEC U1',
               MINT, police(32,600), 'mm')
        d.text((420,365), '< 0,1 V' if vue == 'labo' else '200 mA',
               GOLD, police(100,650), 'mm')
        d.text((420,513), 'Source débranchée' if vue == 'labo' else 'Limite de courant',
               WHITE, police(35), 'mm')
    elif vue:
        im.paste(photo, (36,118))
        if cible:
            x, y, rayon = cible
            x, y = 36+x*768/350, 118+y*504/230
            r = rayon*768/350
            for couleur, ep in [(INK, 8), (GOLD, 4)]:
                d.arc((x-r,y-r,x+r,y+r), -90, -90+int(360*min(1,t/.75)), couleur, ep)
    else:
        g = temps_du_geste(t, bornes)
        coupe(d, g)
        geste = GESTES[int(g//3)]
    y = bloc(d,838,126,415,titre,35,GOLD,650)
    y = bloc(d,838,y+32,407,geste,28,WHITE)
    y = bloc(d,838,y+34,407,controle,24,MINT)
    assert y < 650, (titre,y)
    d.text((36,655), 'Soudure et contrôles   /   Niveau 6', WHITE, police(23))
    for j in range(len(PLANS)):
        x = 633+j*51
        d.rectangle((x,669,x+41,675), '#42605b')
        if j<=i:
            d.rectangle((x,669,x+41*(1 if j<i else t/duree),675), GOLD)
    return im


def monter(film, muet=False):
    meta = film.with_suffix('.json')
    infos = json.loads(meta.read_text())
    if 'atelier' in infos:
        raise ValueError('Utiliser le film court produit par timelapse.py')
    fin, nom = infos['reperes'].pop()
    assert nom == 'Fin'
    debut = round(fin*FPS)/FPS
    parole = voix(muet) if infos.get('phrases') else []   # film muet : atelier muet
    secs = durees(parole)
    duree = sum(secs)
    dites = []
    infos['atelier'] = []
    with tempfile.TemporaryDirectory(dir=film.parent) as temp:
        sortie = Path(temp)/'film.mp4'
        son = bool(infos.get('phrases'))
        filtres = [f'[0:v]trim=end_frame={round(fin*FPS)},setpts=PTS-STARTPTS[a]',
                   f'[0:v]trim=start_frame={round(fin*FPS)},setpts=PTS-STARTPTS[b]',
                   '[1:v]fps=24,format=yuv420p[mid]',
                   '[a][mid][b]concat=n=3:v=1:a=0[v]']
        if son:
            fmt = 'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono'
            if parole:   # entrées 2 et suivantes : une scène par séquence
                filtres += [f'[{i+2}:a]{fmt},adelay={int(ATTENTE*1000)},apad,atrim=end={s},asetpts=PTS-STARTPTS[s{i}]' for i, s in enumerate(secs)]
                filtres += [''.join(f'[s{i}]' for i in range(len(secs)))+f'concat=n={len(secs)}:v=0:a=1,loudnorm=I=-16:TP=-1.5,{fmt},apad,atrim=end={duree},asetpts=PTS-STARTPTS[m]']
            else:
                filtres += [f'anullsrc=r=48000:cl=mono,{fmt},atrim=end={duree}[m]']
            filtres += [f'[0:a]{fmt},apad,atrim=end={debut},asetpts=PTS-STARTPTS[c]',
                        f'[0:a]{fmt},atrim=start={debut},asetpts=PTS-STARTPTS[d]',
                        '[c][m][d]concat=n=3:v=0:a=1[audio]']
        cmd = ['ffmpeg','-loglevel','error','-i',str(film),'-f','rawvideo','-s','1280x720',
               '-pix_fmt','rgb24','-r','12','-i','-',*[x for w,_,_ in parole for x in ('-i',str(w))],'-filter_complex',';'.join(filtres),'-map','[v]']
        if son:
            cmd += ['-map','[audio]','-c:a','aac','-b:a','128k']
        cmd += ['-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
                '-movflags','+faststart','-map_metadata','-1',str(sortie)]
        with sp.Popen(cmd, stdin=sp.PIPE) as ff:
            t = debut
            for i,(etape,_,vue,titre,geste,controle,_) in enumerate(PLANS):
                sec = secs[i]
                bornes = [0,3,6,9,12]
                if parole:
                    dites += [[round(t+ATTENTE+d,2),p] for d,p in parole[i][2]]
                    if not vue:
                        assert len(parole[i][2])==4, 'le schéma attend quatre phrases'
                        bornes = [0]+[ATTENTE+d for d,_ in parole[i][2][1:]]+[sec]
                photo = Image.open(MEDIA/(vue+'.webp')).convert('RGB').resize((768,504), Image.Resampling.LANCZOS) if vue else None
                infos['atelier'].append([round(t,3),etape,titre,geste if vue else ' '.join(GESTES),controle])
                if vue in PAUSES:
                    _, action, suite = PAUSES[vue]
                    infos.setdefault('cartons', []).append([round(t+sec-LECTURE, 3), action+' '+suite])
                    infos['atelier'][-1][-1] += ' '+action+' '+suite
                for k in range(round(sec*12)):
                    ff.stdin.write(plan(i,k/12,photo,sec,bornes).tobytes())
                t += sec
        if ff.returncode:
            raise RuntimeError('Échec du montage')
        for phrase in infos.get('phrases',[]):
            if phrase[0]>=fin:
                phrase[0]=round(phrase[0]+duree,2)
        if infos.get('phrases'):
            infos['phrases'] = sorted(infos['phrases']+dites)
        infos['reperes'].append([round(t,3),nom])
        infos['duree']=round(infos['duree']+duree,1)
        sortie.replace(film)
        meta.write_text(json.dumps(infos,ensure_ascii=False,indent=2)+'\n')


if __name__ == '__main__':
    monter(MEDIA/'timelapse.mp4', muet='--muet' in sys.argv[1:])
