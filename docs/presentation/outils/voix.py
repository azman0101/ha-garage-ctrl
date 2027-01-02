#!/usr/bin/env python3
"""Voix off du film avec Gemini TTS : une requete par scene de voix/script.md, puis voix/voiceover.wav et voix/timings.json.
  GEMINI_API_KEY=… voix.py                   toutes les scenes, puis l'assemblage
  GEMINI_API_KEY=… voix.py historique --no-cache   refait une scene
  voix.py --essai sortie.wav                 lit la phrase d'essai, pleine de jargon
  voix.py --dossier voix/atelier             la meme chose pour l'atelier de soudure
  voix.py --lister                           textes, tailles et durees estimees, sans reseau
Dans une session Claude dont la cle est un secret reseau, GEMINI_API_KEY prend une valeur quelconque : le proxy la remplace.
La cle n'est jamais affichee ni enregistree. Demande ffmpeg (archives FLAC)."""
import argparse,array,base64,hashlib,io,json,os,random,re,subprocess as sp,sys,time,urllib.error,urllib.request,wave
URL='https://generativelanguage.googleapis.com/v1beta/interactions'
MODELE,SECOURS='gemini-3.8-flash-tts',('gemini-3.8-flash-lite-tts','gemini-3.1-flash-tts-preview')
VOIX,TAUX,SILENCE,MAX,DEBIT='Charon',24000,.6,4000,16
STYLE='narrateur francophone qui raconte une histoire vraie à un ami, ton complice, posé et curieux, débit naturel, courte pause après chaque question ; termes techniques anglais prononcés à l’anglaise'
ESSAI="La passerelle reçoit l'ordre par Thread. L'ESP32-C6 réveille alors le MICRF113, qui émet à 433,92 mégahertz. Avant la première mise sous tension, contrôle chaque via sous le module de la révision D. Branche ensuite l'USB-C."
DOSSIER=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','voix')
class Erreur(Exception): pass
class Indisponible(Erreur): "Le modele ne repond plus : un brouillon peut passer au modele de secours."

def scenes(md):
    """[(nom, texte normal, termes a ecouter)] pour chaque section qui contient une voix off."""
    out=[]
    for sec in re.split(r'^## ',md,flags=re.M)[1:]:
        m=re.search(r"^\*\*Voix off\*\*\s*$(.*?)^\*\*À l['’]écran\*\*",sec,re.S|re.M)
        if not m: continue
        nom=re.search(r'`([\w-]+)`',sec.split('\n',1)[0])
        if not nom: raise Erreur('scene sans nom entre backticks : '+sec.split('\n',1)[0])
        lignes=[l[1:].strip() for l in m[1].split('\n') if l.startswith('>')]
        t='\n'.join(lignes); t=re.sub(r'`([^`]*)`',r'\1',t); t=re.sub(r'(\*\*|__)(.+?)\1',r'\2',t,flags=re.S); t=re.sub(r'(?<!\w)([*_])(?!\s)(.+?)(?<!\s)\1(?!\w)',r'\2',t,flags=re.S)
        t='\n\n'.join(' '.join(p.split()) for p in re.split(r'\n\s*\n',t) if p.strip())
        if not t: raise Erreur(f'scene {nom[1]} : texte vide')
        e=re.search(r'^\*\*À écouter\*\* : (.*)$',sec,re.M); out.append((nom[1],t,e[1] if e else ''))
    noms=[n for n,_,_ in out]
    if len(set(noms))<len(noms): raise Erreur('deux scenes portent le meme nom')
    return out
def graphies(t,regles):
    for r in regles: t=re.sub(r'(?<!\w)'+re.escape(r['word'])+r'(?!\w)',lambda _:r['say'],t)
    return t
def empreinte(modele,t): return hashlib.sha256(json.dumps(['gemini',modele,VOIX,STYLE,t],ensure_ascii=False).encode()).hexdigest()
def phrases(t,duree):
    """[(debut, phrase)] : la duree est repartie au prorata des octets."""
    ps=[p for p in re.split(r'(?<=[.?!…])\s+',t) if p]; tot=sum(len(p.encode()) for p in ps); out=[]; d=0
    for p in ps: out.append((round(d,2),p)); d+=duree*len(p.encode())/tot
    return out

def silences(pcm,taux,mini=.15,seuil=.012):
    """[(debut, fin)] des pauses, en secondes : fenetres de 10 ms sous le seuil."""
    n=taux//100; e=array.array('h',pcm); calme=[sum(x*x for x in e[i:i+n])<n*(seuil*32768)**2 for i in range(0,len(e)-n+1,n)]; out=[]; a=None
    for i,c in enumerate(calme+[False]):
        if c and a is None: a=i
        if not c and a is not None:
            if i-a>=mini*100 and a and i<len(calme): out.append((a/100,i/100))
            a=None
    return out
def caler(ps,pauses,total):
    """Place chaque debut de phrase a la fin d'une vraie pause : pauses dans l'ordre, longues et proches du prorata. Sans assez de pauses, garde le prorata.
    Le prorata se compte en temps parle, silences retires : sinon une phrase pleine de virgules est coupee trop tot."""
    if not pauses or len(pauses)<len(ps)-1: return ps
    muet=[sum(b-a for a,b in pauses[:j+1]) for j in range(len(pauses))]; part=1-muet[-1]/total
    best={-1:(0,[])}
    for t,_ in ps[1:]:
        best={j:min((c+abs(pauses[j][1]-muet[j]-t*part)-3*min(1,pauses[j][1]-pauses[j][0]),l+[j]) for k,(c,l) in best.items() if k<j) for j in range(len(pauses)) if any(k<j for k in best)}
    l=min(best.values())[1]; return ps[:1]+[(round(pauses[j][1],2),p) for j,(_,p) in zip(l,ps[1:])]
NIVEAU=-20   # LUFS de chaque prise : Gemini varie de 4 dB d'une scene a l'autre
def gain(wav):
    """Gain en dB qui amene une prise au niveau commun, sans ecreter."""
    t=sp.run(['ffmpeg','-hide_banner','-nostats','-i','-','-af','ebur128=peak=sample','-f','null','-'],input=wav,capture_output=True,check=True).stderr.decode().split('Summary:')[1]
    i,c=(float(re.search(k+r':\s+(-?(?:[\d.]+|inf))',t)[1]) for k in ('I','Peak')); return round(min(NIVEAU-i,-1-c),2) if i>-60 else 0.
def corps(t,modele): return {'model':modele,'input':[{'type':'user_input','content':[{'type':'text','text':t,'annotations':[{'type':'speech_metadata','style':STYLE}]}]}],'response_format':{'type':'audio','mime_type':'audio/wav','sample_rate':TAUX},'generation_config':{'speech_config':[{'voice':VOIX}]}}
def ecrire_wav(pcm,taux=TAUX):
    b=io.BytesIO()
    with wave.open(b,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(taux); w.writeframes(pcm)
    return b.getvalue()
def lire_wav(b):
    with wave.open(io.BytesIO(b)) as w: return (w.getnchannels(),w.getsampwidth(),w.getframerate()),w.readframes(w.getnframes())
def audio(rep):
    """Dernier bloc audio de la reponse, en WAV PCM 16 bits mono."""
    bl=[c for s in rep.get('steps') or [] for c in s.get('content') or [] if c.get('type')=='audio' and c.get('data')]
    if not bl: raise Erreur('reponse sans audio : '+json.dumps(rep,ensure_ascii=False)[:300])
    b=base64.b64decode(bl[-1]['data'])
    if b[:4]!=b'RIFF':
        m=re.search(r'rate=(\d+)',bl[-1].get('mime_type') or ''); return ecrire_wav(b,int(m[1]) if m else TAUX)
    f,pcm=lire_wav(b)   # reecrit : aucun bloc annexe ni metadonnee
    if f[:2]!=(1,2): raise Erreur(f'format audio inattendu : {f}')
    return ecrire_wav(pcm,f[2])
def delai_serveur(entetes,texte):
    v=[float(x) for x in re.findall(r'"?retryDelay"?\s*:\s*"?([\d.]+)s',texte)+re.findall(r'retry in ([\d.]+)\s*s',texte)]
    try: v.append(float(entetes.get('Retry-After') or 0))
    except ValueError: pass
    return max(v,default=0)
def poster(donnees,cle):
    r=urllib.request.Request(URL,json.dumps(donnees).encode(),{'x-goog-api-key':cle,'Content-Type':'application/json','Api-Revision':'2026-05-20'})
    try:
        with urllib.request.urlopen(r,timeout=180) as f: return f.status,{},f.read().decode()
    except urllib.error.HTTPError as e: return e.code,e.headers,e.read().decode('utf-8','replace')
    except (urllib.error.URLError,TimeoutError) as e: return 503,{},f'reseau : {e}'
_dernier=[None]
def demander(t,modele,cle,envoyer=poster,dormir=time.sleep,horloge=time.monotonic,alea=random.random):
    if len(t.encode())>MAX: raise Erreur(f'{len(t.encode())} octets, {MAX} au plus : couper la scene en deux')
    attendu=0; essai=0; pas=60/float(os.environ.get('TTS_RPM') or 10)
    while True:
        if _dernier[0] is not None and (r:=_dernier[0]+pas-horloge())>0: dormir(r)
        _dernier[0]=horloge(); code,ent,txt=envoyer(corps(t,modele),cle)
        if code==200: return audio(json.loads(txt))
        court=' '.join(txt.replace(cle,'***').split())[:300]
        if code in (401,403) or 'API_KEY_INVALID' in txt: raise Erreur(f'cle refusee ({code}) : {court}')
        if code==429 and re.search(r'per ?day|daily',txt,re.I): raise Indisponible(f'quota du jour epuise, il revient a minuit, heure du Pacifique : {court}')
        if code not in (429,500,502,503,504): raise Erreur(f'HTTP {code} : {court}')
        s=delai_serveur(ent,txt); a=max(min(120,5*2**essai)*(1+.2*alea()),s+1 if s else 0); essai+=1
        if attendu+a>300: raise Indisponible(f'abandon apres {attendu:.0f} s d’attente, HTTP {code} : {court}')
        print(f'  HTTP {code}, nouvel essai dans {a:.0f} s',file=sys.stderr); dormir(a); attendu+=a

def ffmpeg(a,b): sp.run(['ffmpeg','-y','-loglevel','error','-i',a,'-map_metadata','-1','-fflags','+bitexact','-flags:a','+bitexact',b],check=True)
def scene(d,nom,t,modele,cle,cache=True,demande=demander):
    """WAV de la scene, depuis le cache si le texte, la voix, le style et le modele n'ont pas change."""
    b=os.path.join(d,nom); e=empreinte(modele,t); j=b+'.tts.json'
    if cache and os.path.exists(j) and json.load(open(j))['sha256']==e:
        if os.path.exists(b+'.flac'): ffmpeg(b+'.flac',b+'.wav')   # le FLAC du depot fait foi : un WAV local peut dater d'une ancienne prise
        if os.path.exists(b+'.wav'): return open(b+'.wav','rb').read(),False
    if not cle: raise Erreur(f'scene {nom} a generer : GEMINI_API_KEY est absente')
    w=demande(t,modele,cle); open(b+'.wav','wb').write(w); ffmpeg(b+'.wav',b+'.flac'); json.dump({'sha256':e,'modele':modele,'voix':VOIX},open(j,'w')); return w,True
def assembler(d,prises):
    fmt=None; pcm=b''; T=[]
    for nom,t,w in prises:
        f,p=lire_wav(w)
        if fmt and f!=fmt: raise Erreur(f'formats differents : {fmt} puis {f} ({nom})')
        g=gain(w); k=10**(g/20); fmt=f; pcm+=array.array('h',(round(x*k) for x in array.array('h',p))).tobytes()+bytes(2*round(SILENCE*f[2])); n=len(p)/2/f[2]
        T.append({'scene':nom,'duree':round(n+SILENCE,3),'gain':g,'phrases':caler(phrases(t,n),silences(p,f[2]),n)})
    open(os.path.join(d,'voiceover.wav'),'wb').write(ecrire_wav(pcm,fmt[2])); json.dump(T,open(os.path.join(d,'timings.json'),'w'),ensure_ascii=False,indent=1); return T
def principal(a,d=None,demande=demander):
    d=d or getattr(a,'dossier',None) or DOSSIER; g=os.path.join(d,'pronunciation.json'); g=g if os.path.exists(g) else os.path.join(DOSSIER,'pronunciation.json')   # graphies communes par defaut
    cle=os.environ.get('GEMINI_API_KEY','')
    if a.essai:
        if not cle: raise Erreur('GEMINI_API_KEY est absente')
        w=demande(ESSAI,MODELE,cle); open(a.essai,'wb').write(w); print(f'{a.essai} : {len(lire_wav(w)[1])/2/TAUX:.1f} s, attendu environ {len(ESSAI.encode())/DEBIT:.0f} s'); return
    S=scenes(open(os.path.join(d,'script.md')).read()); R=json.load(open(g))
    if a.scene and a.scene not in [n for n,_,_ in S]: raise Erreur('scene inconnue : '+a.scene)
    if a.lister:
        for n,t,_ in S: print(f'{n:12} {len(t.encode()):4} octets  ~{len(t.encode())/DEBIT+SILENCE:4.1f} s  {t}')
        return
    for modele in (MODELE,)+(SECOURS if a.brouillon else ()):   # un seul modele pour tout le film
        try: prises=[(n,t,*scene(d,n,graphies(t,R),modele,cle,not (a.no_cache and a.scene in (None,n)),demande)) for n,t,_ in S]; break
        except Indisponible as e:
            if not a.brouillon or modele==SECOURS[-1]: raise
            print(f'{modele} : {e}\nToutes les scenes sont refaites avec le modele suivant.',file=sys.stderr)
    T=assembler(d,[p[:3] for p in prises])
    for (n,t,_,neuf),r,(_,_,ecoute) in zip(prises,T,S):
        o=len(t.encode()); s=r['duree']-SILENCE; print(f"{n:12} {s:5.1f} s  {o:4} octets  {'neuf ' if neuf else 'cache'}  {'SUSPECT : trop long' if s>1.5*o/DEBIT+1 else 'SUSPECT : trop court' if s<.5*o/DEBIT else 'duree normale'}  a ecouter : {ecoute}")
    print(f"total {sum(r['duree'] for r in T):.1f} s, {modele}. La prononciation reste a valider a l'oreille.")
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('scene',nargs='?'); p.add_argument('--no-cache',action='store_true'); p.add_argument('--brouillon',action='store_true',help='autorise les modeles de secours'); p.add_argument('--lister',action='store_true'); p.add_argument('--essai',metavar='WAV'); p.add_argument('--dossier',help='dossier du script (par defaut : voix)')
    try: principal(p.parse_args())
    except Erreur as e: sys.exit(f'voix.py : {e}')
