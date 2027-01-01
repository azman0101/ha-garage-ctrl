#!/usr/bin/env python3
"""Assemble les cinq fiches en carnet.pdf, une page A4 chacune. Avec --verifier : controle seulement.

    pip install markdown && python3 docs/essais/construire.py
"""
import pathlib
import re
import subprocess as sp
import sys
import tempfile

ICI = pathlib.Path(__file__).resolve().parent
FICHES = sorted(ICI.glob('[1-5]-*.md'))
SECTIONS = ['Matériel', 'Étapes', 'Résultat attendu', 'En cas d\'échec']
CSS = """@page{size:A4;margin:11mm 13mm}*{box-sizing:border-box}body{font:10.8pt/1.38 "DejaVu Sans",Arial,sans-serif;color:#111;margin:0}
section{break-after:page;break-inside:avoid}section:last-child{break-after:auto}h1{font-size:17pt;margin:0 0 5pt;border-bottom:2pt solid #0b6b45;padding-bottom:3pt}
h2{font-size:11.5pt;margin:9pt 0 3pt;color:#0b6b45}p{margin:3pt 0}ul,ol{margin:2pt 0;padding-left:16pt}li{margin:1.5pt 0}a{color:inherit;text-decoration:none}
table{border-collapse:collapse;width:100%;margin:5pt 0;font-size:9.2pt}td,th{border:.6pt solid #777;padding:3pt 5pt;text-align:left;vertical-align:top}th{background:#e7f0eb}
td:empty{height:27pt}code{font-family:"DejaVu Sans Mono",monospace;font-size:.9em}@media screen{body{max-width:40em;margin:1em auto;padding:0 1em}}"""
JS = """const {chromium}=require('playwright');(async()=>{const n=await chromium.launch(),p=await n.newPage();await p.goto('file://'+process.argv[1]);
const h=await p.evaluate(()=>[...document.querySelectorAll('section')].map(s=>s.scrollHeight));await p.pdf({path:process.argv[2],preferCSSPageSize:true,printBackground:true});await n.close();console.log(h.join(' '))})()"""


def verifier():
    assert len(FICHES) == 5, 'il faut cinq fiches'
    for f in FICHES:
        t = f.read_text()
        titres = re.findall(r'^## (.+)$', t, re.M)
        assert [s for s in SECTIONS if any(x.startswith(s) for x in titres)] == SECTIONS, f'{f.name} : sections {titres}'
        assert re.search(r'^(\|[^|\n]*)?(\| ){3,}\|?$|\| \| \|$', t, re.M), f'{f.name} : pas de case à remplir'
        for lien in re.findall(r'\]\(([^)#]+)', t):
            assert (ICI/lien).exists(), f'{f.name} : lien mort {lien}'
    assert all(f.name in (ICI/'README.md').read_text() for f in FICHES)


if __name__ == '__main__':
    verifier()
    if '--verifier' in sys.argv: print('carnet complet'); sys.exit()
    import markdown
    corps = ''.join('<section>' + markdown.markdown(re.sub(r'^(\d\. .*:)\n\n\|', r'\1\n\n|', f.read_text(), flags=re.M), extensions=['tables', 'sane_lists']) + '</section>' for f in FICHES)
    corps = re.sub(r'<li>\s*<p>(.*?)</p>\s*</li>', r'<li>\1</li>', corps, flags=re.S)
    corps = re.sub(r' ([?:;»])', '\u00a0\\1', corps).replace('« ', '«\u00a0')   # pas de ponctuation seule en debut de ligne
    with tempfile.TemporaryDirectory() as t:
        h = pathlib.Path(t)/'c.html'
        h.write_text(f'<!doctype html><html lang="fr"><meta charset="utf-8"><title>Carnet d’essais</title><style>{CSS}</style>{corps}')
        sp.run(['node', '-e', JS, str(h), str(ICI/'carnet.pdf')], check=True)
    d = (ICI/'carnet.pdf').read_bytes()
    pages = len(re.findall(rb'/Type\s*/Page\b', d))
    assert pages == 5, f'{pages} pages au lieu de 5 : raccourcir une fiche'
    print('carnet.pdf : 5 pages')
