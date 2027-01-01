#!/usr/bin/env python3
"""Aide-memoire d'une page, avec les motifs de LED lus dans led.h. Avec --verifier : controle seulement.

    python3 docs/utilisation/construire.py     # ecrit aide-memoire.html et .pdf (demande Node et Playwright)
"""
import pathlib
import re
import subprocess as sp
import sys
import tempfile

ICI = pathlib.Path(__file__).resolve().parent
LED = ICI.parents[1]/'firmware/gateway/led.h'
LIGNES = [  # motif, ce qu'on voit, sens, action
    ('LED_OK', 'Allumée 2 s', 'Connectée', 'Rien à faire.'),
    ('LED_SEARCH', 'Un éclat par seconde', 'Ne trouve pas le réseau Thread', 'Routeur Thread allumé ? Attendre 2 min, puis appeler l’installateur.'),
    ('LED_REFUSED', 'Scintille 2 s', 'Ordre refusé', 'Regarder les deux portes. Réessayer une fois si aucune n’a bougé.'),
    ('LED_BATTERY', 'Deux éclats, pause', 'Batterie faible', 'Brancher l’USB.'),
    ('LED_UPDATE', 'Allumée, brefs creux', 'Mode mise à jour', 'Rien : il s’arrête seul après 15 min.'),
]
CSS = """@page{size:A4;margin:12mm 13mm}*{box-sizing:border-box}body{font:10.8pt/1.35 "DejaVu Sans",Arial,sans-serif;color:#111;margin:0}
h1{font-size:21pt;margin:0 0 4pt;border-bottom:2.5pt solid #0b6b45;padding-bottom:4pt}h2{font-size:14pt;margin:9pt 0 4pt;color:#0b6b45}p{margin:4pt 0}
table{border-collapse:collapse;width:100%}td,th{border:.7pt solid #777;padding:3.5pt 6pt;text-align:left;vertical-align:middle}th{background:#e7f0eb}svg{display:block;width:100%;height:auto}
.b td:first-child{font-weight:bold;width:34%}.n{font-size:10pt;color:#444}@media screen{body{max-width:46em;margin:1em auto;padding:0 1em}}"""


def durees(nom):
    """Execute led_step pour ce motif."""
    src = f'#include <cstdio>\n#include "led.h"\nint main(){{for(int i=0;led_step({nom},i);i++)printf("%d ",led_step({nom},i));}}'
    with tempfile.TemporaryDirectory() as t:
        sp.run(['g++', '-std=c++20', '-x', 'c++', '-', '-I', str(LED.parent), '-o', t + '/m'], input=src, text=True, check=True)
        r = sp.run([t + '/m'], capture_output=True, text=True, check=True).stdout
    return list(map(int, r.split()))


def frise(nom, total=4000, l=400):
    """Quatre secondes de LED : blocs pleins = allumee."""
    d, t, blocs = durees(nom), 0, []
    boucle = nom not in ('LED_OK', 'LED_REFUSED')
    i = 0
    while t < total and (boucle or i < len(d)):
        x = min(d[i % len(d)], total - t)
        if i % len(d) % 2 == 0: blocs.append(f'<rect x="{t * l / total:.1f}" y="2" width="{x * l / total:.1f}" height="26" fill="#c62828"/>')
        t += x
        i += 1
    grad = ''.join(f'<path d="M{k * l / 4:.0f} 28v6" stroke="#555"/>' for k in range(1, 4))
    return f'<svg viewBox="0 0 {l} 36" role="img" aria-label="rythme sur 4 secondes"><rect width="{l}" height="30" fill="#ececec" stroke="#777"/>{"".join(blocs)}{grad}</svg>'


def page():
    noms = re.findall(r'LED_[A-Z]+', re.search(r'enum LedMotif[^{]*{([^}]*)}', LED.read_text())[1])
    assert set(noms) - {'LED_COUNT'} == {l[0] for l in LIGNES}, 'un motif de led.h manque dans l’aide-memoire'
    motifs = ''.join(f'<tr><td style="width:31%">{frise(n)}</td><td><b>{v}</b></td><td>{s}</td><td>{a}</td></tr>' for n, v, s, a in LIGNES)
    return f"""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Aide-mémoire de la passerelle</title><style>{CSS}</style>
<h1>Passerelle de garage : aide-mémoire</h1>
<p><b>Commander :</b> bouton « Porte 1 » ou « Porte 2 » dans Home Assistant. <b>Recharger :</b> brancher l’USB.</p>
<h2>Sans Home Assistant : le bouton BOOT</h2><table class="b"><tr><td>1 appui court</td><td>Porte 1. Part 1 s après</td></tr><tr><td>2 appuis courts</td><td>Porte 2. Part 1 s après</td></tr>
<tr><td>Tenir 2 s ou plus</td><td>Affiche l’état sur la LED. Ne commande aucune porte</td></tr>
<tr><td>Un doute ?</td><td><b>Ne pas réappuyer.</b> Attendre 3 s, regarder les deux portes. Un seul nouvel essai, si aucune n’a bougé et que la zone est libre</td></tr></table>
<h2>LED de statut</h2><p>Éteinte en usage normal : tenir BOOT 2 s pour l’interroger. Les frises montrent 4 secondes, en rouge quand elle est allumée.</p>
<table><tr><th>Rythme</th><th>On voit</th><th>Sens</th><th>À faire</th></tr>{motifs}</table><p class="n">L’autre LED, près de la fiche de batterie, reste allumée pendant la charge. Pendant un appui court sur BOOT, la LED de statut s’allume le temps de l’émission. Elle ne dit pas si la porte a bougé.</p>
<h2>Rien ne répond</h2><table class="b"><tr><td>Aucune lumière en tenant BOOT</td><td>Batterie vide : brancher l’USB, attendre 10 min</td></tr>
<tr><td>Boutons grisés dans Home Assistant</td><td>Tenir BOOT 2 s. Si la LED reste allumée 2 s, redémarrer Home Assistant. Sinon, appeler l’installateur</td></tr>
<tr><td>La LED s’allume après l’appui, la porte ne bouge pas</td><td>Essayer la télécommande d’origine. Si elle marche, rapprocher la passerelle de la porte. Sinon, le moteur est en cause</td></tr></table>
<h2>Réservé à l’installateur</h2><p>Nouveau réseau Thread, mise à jour, carte à donner : il faut un ordinateur. Suivre le guide <b>docs/utilisation</b> du projet ha-garage-ctrl. Une coupure de courant ou du routeur ne demande rien : la carte se reconnecte seule.</p>
"""


if __name__ == '__main__':
    h, f = page(), ICI/'aide-memoire.html'
    if '--verifier' in sys.argv:
        assert f.read_text() == h, 'aide-memoire.html n’est plus à jour avec led.h : relancer construire.py'
        for lien in re.findall(r'\]\(([^)#:]+)(?:#[^)]*)?\)', (ICI/'README.md').read_text()): assert (ICI/lien).exists(), f'lien mort {lien}'
        print('aide-mémoire à jour')
        sys.exit()
    f.write_text(h)
    js = "const {chromium}=require('playwright');(async()=>{const n=await chromium.launch(),p=await n.newPage();await p.goto('file://'+process.argv[1]);await p.pdf({path:process.argv[2],preferCSSPageSize:true,printBackground:true});await n.close()})()"
    sp.run(['node', '-e', js, str(f), str(ICI/'aide-memoire.pdf')], check=True)
    n = len(re.findall(rb'/Type\s*/Page\b', (ICI/'aide-memoire.pdf').read_bytes()))
    assert n == 1, f'{n} pages au lieu d’une'
    print('aide-memoire.pdf : 1 page')
