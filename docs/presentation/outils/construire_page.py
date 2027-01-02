#!/usr/bin/env python3
"""Construit ../index.html depuis page.html. Echoue si un chiffre cite ne figure pas dans sa source.
Usage : construire_page.py [--autonome sortie.html]   (--autonome : un seul fichier, medias inclus, pour le telephone)

Ecritures de page.html :
  {{valeur|statut|SOURCE#ancre}}            chiffre relie a sa source ; la valeur doit y figurer
  {{valeur|statut|SOURCE#ancre|texte}}      idem, quand la source l'ecrit autrement
  {{git:commit}} {{photo:nom}} {{img:nom|description|legende}}   [[mot|terme]]  mot du glossaire
Statuts : con (choix ou consigne, sans etiquette), cal, est, sim, com, pc, att (a mesurer)."""
import base64,html,json,mimetypes,os,re,subprocess as sp,sys
from datetime import datetime
from zoneinfo import ZoneInfo
ICI=os.path.dirname(os.path.abspath(__file__)); P=os.path.dirname(ICI); R=os.path.abspath(P+'/../..')
GH='https://github.com/azman0101/ha-garage-ctrl/'
SRC=dict(A='hardware/docs/A-architecture-bom.md',B='hardware/docs/B-schema.md',C='hardware/docs/C-routage-rf-antenne.md',D='hardware/docs/D-simulation-verification-fabrication.md',E='hardware/docs/E-firmware-home-assistant.md',F='hardware/docs/F-mesures-prototype.md',G='hardware/docs/G-boitier.md',
 FG='firmware/archive-batterie/README.md',FU='firmware/gateway/README.md',E5='docs/essais/5-portes.md',R='README.md',HW='hardware/README.md',B2='hardware/docs/B2-table-connexions.md',PCB='hardware/garage-gateway.kicad_pcb')
STAT=dict(con=('choix ou consigne',''),cal=('calculé','calculé'),est=('estimé','estimé'),sim=('simulé','simulé'),com=('compilé','compilé'),pc=('vérifié sur ordinateur','vérifié sur PC'),att=('à mesurer','à mesurer'))
GLOSSAIRE=json.load(open(ICI+'/glossaire.json')); PHOTOS=json.load(open(ICI+'/photos.json'))
E=[]; TXT={k:open(f'{R}/{v}').read() for k,v in SRC.items()}
norm=lambda s: re.sub(r'\s+',' ',re.sub(r'[*`]','',s).replace('\u202f',' ').replace('\xa0',' ').replace('’',"'")).strip()
slug=lambda t: re.sub(r'[^\w\- ]','',re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',t).lower()).strip().replace(' ','-')
def section(k,anc):
    t=TXT[k]
    if not anc: return t
    ls=t.split('\n')
    for i,l in enumerate(ls):
        if (m:=re.match(r'(#+) (.*)',l)) and slug(m[2])==anc:
            j=next((j for j in range(i+1,len(ls)) if (n:=re.match(r'(#+) ',ls[j])) and len(n[1])<=len(m[1])),len(ls)); return '\n'.join(ls[i:j])
    E.append(f'ancre absente : {k}#{anc}'); return ''
def url(ref):
    k,_,a=ref.partition('#'); 
    if k not in SRC: E.append('source inconnue : '+ref); return '#'
    section(k,a); return f'{GH}blob/main/{SRC[k]}'+(f'#{a}' if a else '')
compte=lambda c: len(re.findall(r"\n\s*\(%s\b"%c,TXT["PCB"]))
CITES=[]
def chiffre(m):
    p=m[1].split('|')
    if len(p)<3: E.append('macro : '+m[0]); return ''
    v,s,ref=p[:3]; att='|'.join(p[3:]) or v; k,_,a=ref.partition('#')
    if s not in STAT: E.append(f'statut : {m[0]}')
    if k=='PCB': ok=att in (f'{compte(c)} {n}' for n,c in (('segments','segment'),('vias','via')))
    else: ok=re.search(r'(?<![\w,.])'+re.escape(norm(att))+r'(?![\w]|,\d)',norm(section(k,a))) is not None
    if not ok: E.append(f'« {att} » absent de {ref}')
    CITES.append((v,STAT[s][0],ref)); t=f'<small>{STAT[s][1]}</small>' if STAT[s][1] else ''
    return f'<a class="n {s}" href="{url(ref)}" title="Source : {SRC[k]} ({STAT[s][0]})">{v}{t}</a>'
MOIS={12:'déc.',1:'janv.'}
def commit(m):
    h,d=sp.run(['git','show','-s','--format=%h|%aI',m[1]],cwd=R,capture_output=True,text=True,check=True).stdout.strip().split('|'); d=datetime.fromisoformat(d).astimezone(ZoneInfo('Europe/Paris'))
    return f'<a class="n" href="{GH}commit/{h}">{d.day} {MOIS[d.month]}, {d:%H:%M}</a>'
VUS=[]
def terme(m):
    mot,_,cle=m[1].partition('|'); cle=cle or mot
    if cle not in GLOSSAIRE: E.append('terme absent du glossaire : '+cle); return mot
    if cle in VUS: return f'<a class="g" href="#g-{slug(cle)}">{mot}</a>'
    VUS.append(cle); return f'<a class="g" href="#g-{slug(cle)}"><dfn>{mot}</dfn></a> <span class="def">({GLOSSAIRE[cle][0]})</span>'
def taille(f):
    from PIL import Image
    return Image.open(f'{P}/{f}').size
def image(m):
    n,alt,leg=(m[1].split('|')+[''])[:3]; f=f'media/{n}.webp'
    if not os.path.exists(f'{P}/{f}'): E.append('image absente : '+f); return ''
    w,h=taille(f); return f'<figure><img src="{f}" width="{w}" height="{h}" loading="lazy" alt="{html.escape(alt)}"><figcaption>Image de synthèse. {leg}</figcaption></figure>'
def photo(m):
    x=next(x for x in PHOTOS if x['nom']==m[1]); f=next((f'photos/{m[1]}{e}' for e in ('.jpg','.jpeg','.png','.webp') if os.path.exists(f'{P}/photos/{m[1]}{e}')),None)
    if f: w,h=taille(f); return f'<figure class="photo"><img src="{f}" width="{w}" height="{h}" loading="lazy" alt="Photo : {html.escape(x["titre"])}"><figcaption>Photo réelle : {x["titre"]}</figcaption></figure>'
    return f'<div class="slot"><b>Ta photo ici : {x["titre"]}</b><span>{x["cadrage"]}</span><code>photos/{m[1]}.jpg</code></div>'
s=open(ICI+'/page.html').read()
t,q,z=s.partition('</style>'); s=t+q+re.sub(r'(?<=\S) (?=[?!:;»](?:\W|$))','\xa0',z).replace('« ','«\xa0'); s=re.sub(r'(?<=\d) (?=(?:V|A|MHz|mA|µA|mm|cm|m|dB|dBm|ms|µs|s|bits|mAh|%|Mo)(?![\w-]))','\xa0',s)   # espaces insecables
s=re.sub(r'\{\{git:(\w+)\}\}',commit,s); s=re.sub(r'\{\{img:([^}]*)\}\}',image,s); s=re.sub(r'\{\{photo:([\w-]+)\}\}',photo,s)
s=re.sub(r'\{\{([^{}:]+\|[^{}]*)\}\}',chiffre,s)
corps,sep,script=s.partition('<!--SCRIPT-->'); corps=re.sub(r'\[\[([^\]]+)\]\]',terme,corps); script=re.sub(r'\[\[([^\]]+)\]\]',terme,script)
for c in GLOSSAIRE:
    if c not in VUS: E.append('terme jamais utilise : '+c)
gl=''.join(f'<div id="g-{slug(c)}"><dt>{c}</dt><dd>{(d[1] or d[0])}</dd></div>' for c,d in sorted(GLOSSAIRE.items(),key=lambda x:slug(x[0])))
gl=re.sub(r'\{\{([^{}:]+\|[^{}]*)\}\}',chiffre,gl)
ph=''.join(f'<tr><td data-l="Photo"><b>{x["titre"]}</b><br><code>{x["nom"]}.jpg</code></td><td data-l="Moment">{x["moment"]}</td><td data-l="Cadrage">{x["cadrage"]}</td><td data-l="Éclairage">{x["lumiere"]}</td></tr>' for x in PHOTOS)
tl=json.load(open(P+'/media/timelapse.json')); TX=tl.get('phrases') or []
atelier=tl.get('atelier',[])
for t,etape,titre,geste,controle in atelier:   # chiffres du film : memes sources que ceux de la page
    dit=' '.join(p for d,p in TX if t<=d<tl['reperes'][-1][0]) if t==atelier[0][0] else ''   # la voix de l'atelier, une seule fois
    for v in re.findall(r'\d+(?:,\d+)?\s(?:mA|V)\b',geste+' '+controle+' '+dit.replace(' milliampères',' mA').replace(' volts',' V')):
        a='assemblage-et-première-mise-sous-tension'
        if re.search(r'(?<![\w,.])'+re.escape(norm(v))+r'(?!\w)',norm(section('D',a))) is None: E.append(f'atelier, « {titre} » : « {v} » absent de D#{a}')
        CITES.append((v,'atelier du film','D#'+a))
def chrono(t):
    return f'{int(t)//60}:{int(t)%60:02d}'
def bouton(t,nom):
    return f'<button type="button" data-t="{t}">{html.escape(nom)} <small>{chrono(t)}</small></button>'
debut=atelier[0][0] if atelier else None; parle=any(atelier and debut<=t<tl['reperes'][-1][0] for t,_ in TX)
reperes=''.join(bouton(t,n) for t,n in tl['reperes'] if not atelier or t<debut)
texte=''
if atelier:
    conclusion=tl['reperes'][-1][0]
    reperes+=f'<div class="atelier">Atelier de soudure{"" if parle else " · sans voix off"}</div>'
    reperes+=''.join(bouton(t,titre) for t,_,titre,_,_ in atelier)+bouton(conclusion,'Conclusion')
    texte='<details id="gestes"><summary>Lire les gestes et les contrôles de l’atelier</summary>'
    for t,etape,titre,geste,controle in atelier:
        texte+=f'<article>{bouton(t,titre)}<p>{html.escape(geste)} {html.escape(controle)}</p></article>'
    texte+='</details>'
tx='<details id="transcription" class="transcription" open><summary>Transcription de la voix off</summary><p>Touche une phrase pour l’entendre.</p><div>'+' '.join(f'<button type="button" data-t="{t}">{html.escape(p)}</button>' for t,p in TX)+'</div></details>' if TX else ''
vb=json.load(open(P+'/media/boitier.json')); TG=norm(TXT['G'])
for x in vb['ecran']:   # chiffres de la video du boitier : tous dans la doc G
    for v in re.findall(r'\d+(?:,\d+)?(?:(?: × \d+(?:,\d+)?)+)?\s(?:mm|cm³|MPa|°C|%|kg)',x):
        if re.search(r'(?<![\w,.])'+re.escape(norm(v))+r'(?!\w)',TG) is None: E.append(f'video du boitier : « {v} » absent de G')
        CITES.append((v,'video du boitier','G'))
tb='<details id="texte-boitier" class="transcription"><summary>Transcription de la vidéo du boîtier</summary><p>Touche une phrase pour l’entendre.</p><div>'+' '.join(f'<button type="button" data-t="{t}">{html.escape(p)}</button>' for t,p in vb['phrases'])+'</div></details>'
s=(corps+sep+script).replace('@@REPERES_BOITIER@@',''.join(bouton(t,n) for t,n in vb['reperes'])).replace('@@DUREE_BOITIER@@',chrono(round(vb['duree']))).replace('@@TRANSCRIPTION_BOITIER@@',tb).replace('@@GLOSSAIRE@@',gl).replace('@@PHOTOS@@',ph).replace('@@REPERES@@',reperes).replace('@@TRANSCRIPTION@@',texte+tx).replace('@@DUREE@@',chrono(round(tl['duree']))).replace('@@SON@@','Voix de synthèse (Gemini), sous-titres et transcription.' if parle else 'L’atelier est sans son. La voix de synthèse (Gemini) reprend pour la conclusion.' if TX else 'Film sans son.').replace('<!--SCRIPT-->','')
# liens @SOURCE#ancre
s=re.sub(r'href="@(\w+(?:#[^"]*)?)"',lambda m:f'href="{url(m[1])}"',s)
s=re.sub(r'href="@/([^"]+)"',lambda m:(os.path.exists(f'{R}/{m[1]}') or E.append('fichier absent : '+m[1])) and f'href="{GH}blob/main/{m[1]}"' or '',s)
brut=html.unescape(re.sub(r'<(style|script|title|svg)\b.*?</\1>|alt="[^"]*"','',corps,flags=re.S)); brut=re.sub(r'<(?!dfn)[^>]*>','',brut)
for c in GLOSSAIRE:   # un mot du glossaire est explique des sa premiere apparition
    m=re.search(r'(?<![\w-])'+re.escape(c)+r's?(?![\w-])',brut,re.I)
    if m and not brut[:m.start()].endswith('<dfn>'): E.append(f'« {c} » apparait avant son explication : …{brut[max(0,m.start()-50):m.end()+20]!r}')
ids=set(re.findall(r'\bid="([^"]+)"',s)); E+=[f'lien interne mort : #{a}' for a in set(re.findall(r'href="#([^"]+)"',s))-ids-{''} if '$' not in a]
tout=' '.join(TXT.values()); E+=['video absente de la documentation : '+u for u in re.findall(r'href="(https://www\.youtube[^"]+)"',s) if html.unescape(u) not in tout]
E+=['macro restante : '+x for x in re.findall(r'\{\{[^}]*\}\}|\[\[[^\]]*\]\]|@@\w+@@',s)]
E+=['media absent : '+f for f in re.findall(r'(?:src|poster)="((?:media|photos)/[^"]+)"',s) if not os.path.exists(f'{P}/{f}')]
if E: sys.exit('ECHEC\n'+'\n'.join(dict.fromkeys(E)))
s='<!-- Genere par outils/construire_page.py depuis outils/page.html : ne pas modifier ici. -->\n'.join(s.split('<!--NOTE-->'))
open(P+'/index.html','w').write(s); json.dump(CITES,open(os.environ.get('CITES','/dev/null'),'w'),ensure_ascii=False,indent=0)
open(P+'/photos/README.md','w').write('# Photos à prendre\n\n<!-- généré par outils/construire_page.py depuis outils/photos.json -->\n\nDéposer ici les photos sous le nom indiqué, puis lancer `outils/construire_page.py`. **Retirer d\'abord la position GPS** (`exiftool -all= *.jpg`) et vérifier qu\'aucun code de porte, écran Thread ou mot de passe n\'est visible.\n\n| Fichier | Moment | Cadrage | Éclairage |\n|---|---|---|---|\n'+''.join(f'| `{x["nom"]}.jpg` | {x["moment"]} | {x["cadrage"]} | {x["lumiere"]} |\n' for x in PHOTOS))
print(f'index.html : {len(CITES)} chiffres retrouves dans leur source, {len(VUS)} termes, {len(s)//1024} Ko')
if '--autonome' in sys.argv:
    o=sys.argv[sys.argv.index('--autonome')+1]; f=lambda m:m[1]+f'data:{mimetypes.guess_type(m[2])[0] or "font/woff2"};base64,'+base64.b64encode(open(f'{P}/{m[2]}','rb').read()).decode()+m[3]
    open(o,'w').write(re.sub(r"((?:src|poster)=\"|url\(')((?:media|photos)/[^\"']+)(\"|')",f,s)); print(o,os.path.getsize(o)//1024,'Ko')
