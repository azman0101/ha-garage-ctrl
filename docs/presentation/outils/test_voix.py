"""Tests de voix.py, sans reseau : python3 docs/presentation/outils/test_voix.py"""
import argparse,base64,io,json,os,sys,tempfile,unittest
from contextlib import redirect_stdout,redirect_stderr
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import voix as V
MD="""# T
## Direction
> jamais lu
## Scène 1 : `intro` (0:00)
**Voix off**
> Un **Pod** et `kubectl get pods`
> en *deux* lignes, snake_case_ok.
>
> Second paragraphe.

**À l’écran**
> pas lu
**À écouter** : Pod
## Scène 2 : `fin`
**Voix off**
> Fini.
**À l'écran**
- rien
"""
def son(s): return V.ecrire_wav(bytes(2*int(s*V.TAUX)))
def rep(b,mime='audio/wav'): return json.dumps({'steps':[{'content':[{'type':'text'},{'type':'audio','data':base64.b64encode(b).decode(),'mime_type':mime}]}]})
def options(**k): return argparse.Namespace(**{'scene':None,'no_cache':False,'brouillon':False,'lister':False,'essai':None,**k})
class Texte(unittest.TestCase):
    def test_extraction(self): self.assertEqual(V.scenes(MD),[('intro','Un Pod et kubectl get pods en deux lignes, snake_case_ok.\n\nSecond paragraphe.','Pod'),('fin','Fini.','')])
    def test_script_du_film(self):
        self.assertEqual([n for n,_,_ in V.scenes(open(V.DOSSIER+'/script.md').read())],['titre','batterie','historique','bascule','cerveau','simulations','dessin','antenne','boitier','essais','fin'])
    def test_graphies_mot_entier_et_casse(self): self.assertEqual(V.graphies('Pod Pods pod (Pod)',[{'word':'Pod','say':'Podd'}]),'Podd Pods pod (Podd)')
    def test_phrases_calees_sur_les_pauses(self):
        ps=[(0,'A.'),(4.3,'B.'),(12.8,'C.')]
        self.assertEqual(V.caler(ps,[(2,2.2),(4.5,5.3),(8,8.2),(11,11.9)],17),[(0,'A.'),(5.3,'B.'),(11.9,'C.')])   # longues pauses, pas les virgules
        self.assertEqual(V.caler(ps,[(4,5)],17),ps)   # pas assez de pauses : prorata
        bloc=V.phrases('Troisième forme : le bloc. Des lignes nettes, un fond foncé, un couvercle clair, et un joint creux entre les deux. Ici aussi, la façade cache la bosse. Il te faut donc deux couleurs de plastique.',12.6)
        self.assertEqual([d for d,_ in V.caler(bloc,[(.77,1.05),(1.59,2.18),(2.88,3.03),(3.11,3.56),(4.43,5.06),(5.99,6.66),(7.77,8.42),(10.46,11.)],12.6)],[0,2.18,8.42,11.])   # une phrase pleine de virgules
    def test_phrases_au_prorata(self): self.assertEqual(V.phrases('Abc. Abcdefg. Oui',16),[(0,'Abc.'),(4.27,'Abcdefg.'),(12.8,'Oui')])
class Reseau(unittest.TestCase):
    def setUp(self): V._dernier[0]=None; self.t=0; self.dodos=[]
    def dormir(self,s): self.dodos.append(s); self.t+=s
    def appel(self,reps,t='Bonjour.'):
        it=iter(reps)
        def envoyer(c,cle): self.corps=c; return next(it)
        with redirect_stderr(io.StringIO()): return V.demander(t,V.MODELE,'CLE',envoyer,self.dormir,lambda:self.t,lambda:0)
    def test_corps_sans_consigne(self): self.appel([(200,{},rep(son(1)))]); c=self.corps['input'][0]['content'][0]; self.assertEqual((c['text'],c['annotations'][0]['style']),('Bonjour.',V.STYLE))
    def test_pcm_brut(self): self.assertEqual(V.lire_wav(self.appel([(200,{},rep(bytes(3200),'audio/l16;rate=16000'))]))[0],(1,2,16000))
    def test_reprise_respecte_le_serveur(self):
        self.appel([(429,{},'Please retry in 58s'),(503,{'Retry-After':'2'},''),(200,{},rep(son(1)))]); self.assertEqual(self.dodos[0],59); self.assertEqual(self.dodos[1],10)
    def test_abandon_a_300_s(self):
        with self.assertRaises(V.Indisponible): self.appel([(500,{},'')]*20)
        self.assertLessEqual(self.t,330)
    def test_quota_du_jour_sans_attente(self):
        with self.assertRaises(V.Indisponible): self.appel([(429,{},'GenerateRequestsPerDayPerProject')])
        self.assertEqual(self.dodos,[])
    def test_cle_refusee_et_masquee(self):
        for code,txt in ((401,'CLE'),(403,'CLE'),(400,'API_KEY_INVALID CLE')):
            with self.assertRaises(V.Erreur) as e: self.appel([(code,{},txt)])
            self.assertNotIn('CLE',str(e.exception).replace('API_KEY',''))
    def test_debit(self): self.appel([(200,{},rep(son(1)))]); self.appel([(200,{},rep(son(1)))]); self.assertEqual(self.dodos,[6])
    def test_trop_long(self):
        with self.assertRaises(V.Erreur): self.appel([],'é'*2001)
    def test_sans_audio(self):
        with self.assertRaises(V.Erreur): self.appel([(200,{},'{"steps":[]}')])
class Cache(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.mkdtemp(); open(self.d+'/script.md','w').write(MD); open(self.d+'/pronunciation.json','w').write('[{"word":"Pod","say":"Podd"}]'); self.appels=[]; os.environ['GEMINI_API_KEY']='x'
    def demande(self,t,m,c): self.appels.append((m,t)); return son(1)
    def lancer(self,demande=None,**k):
        with redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()): V.principal(options(**k),self.d,demande or self.demande)
    def test_cache_flac_et_scene_seule(self):
        self.lancer(); self.assertEqual(len(self.appels),2); self.assertIn('Podd',self.appels[0][1])
        T=json.load(open(self.d+'/timings.json')); self.assertEqual(T[0]['duree'],1.6); self.assertIn('Pod ',T[0]['phrases'][0][1])
        os.remove(self.d+'/intro.wav'); self.lancer(); self.assertEqual(len(self.appels),2)
        self.lancer(scene='fin',no_cache=True); self.assertEqual(self.appels[2][1],'Fini.'); self.assertEqual(len(self.appels),3)
        open(self.d+'/script.md','w').write(MD.replace('Fini.','Fin.')); self.lancer(); self.assertEqual(len(self.appels),4)
    def test_secours_refait_tout(self):
        def d(t,m,c):
            if m==V.MODELE and t=='Fini.': raise V.Indisponible('x')
            return self.demande(t,m,c)
        with self.assertRaises(V.Indisponible): self.lancer(d)
        self.appels=[]; self.lancer(d,brouillon=True,no_cache=True); self.assertEqual([m for m,_ in self.appels],[V.MODELE]+[V.SECOURS[0]]*2)
    def test_formats_differents(self):
        with self.assertRaises(V.Erreur): V.assembler(self.d,[('a','A.',son(1)),('b','B.',V.ecrire_wav(bytes(100),16000))])
if __name__=='__main__': unittest.main(warnings='ignore')
