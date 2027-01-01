// Controle ../index.html dans Chromium, hors ligne, a 390 et 1440 px. Usage : node verifier.js [dossier_captures] [page.html]
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
const out=process.argv[2],page_=path.resolve(process.argv[3]||__dirname+'/../index.html');
(async()=>{const nav=await chromium.launch();let ko=0;const dit=(ok,m)=>{if(!ok)ko++;console.log((ok?'ok   ':'ECHEC ')+m)};
for(const [w,h] of [[390,844],[1440,900]]){
 const ctx=await nav.newContext({viewport:{width:w,height:h},hasTouch:w<500});const p=await ctx.newPage();const err=[],req=[];
 p.on('console',m=>['error','warning'].includes(m.type())&&err.push(m.text()));p.on('pageerror',e=>err.push(String(e)));p.on('request',r=>/^(file|data|blob):/.test(r.url())||req.push(r.url()));p.on('requestfailed',r=>r.url().includes('mp4')||err.push('fichier : '+r.url()));
 await p.goto('file://'+page_);await p.evaluate(()=>document.fonts.ready);
 const T=n=>`[${w}] ${n}`;
 dit(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),T('pas de defilement horizontal'));
 dit(await p.locator('section[data-n]').count()===7,T('7 niveaux'));
 for(const i of await p.locator('img').all()){await i.scrollIntoViewIfNeeded()} await p.waitForTimeout(300);
 dit(await p.evaluate(()=>[...document.images].every(i=>i.naturalWidth>0&&i.alt.length>9)),T('images chargees, avec texte alternatif'));
 dit(await p.evaluate(()=>[...document.querySelectorAll('svg')].every(s=>s.getAttribute('aria-label'))),T('schemas decrits'));
 dit(await p.evaluate(()=>[...document.querySelectorAll('button,a,input')].every(e=>(e.textContent||'').trim()||e.getAttribute('aria-label')||e.labels?.length)),T('commandes nommees'));
 dit(await p.evaluate(()=>[...document.querySelectorAll('a[href^="#"]')].every(a=>document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1))))),T('liens internes'));
 // film
 const d=await p.evaluate(async()=>{const v=document.querySelector('#film');if(v.readyState<1){v.load();await new Promise(r=>v.onloadedmetadata=r)}return[v.duration,v.videoWidth,v.autoplay]});dit(Math.abs(d[0]-require("../media/timelapse.json").duree)<0.2&&d[1]===1280&&!d[2],T('film '+d[0].toFixed(1)+' s, sans lecture automatique'));
 await p.locator('#reperes button').nth(3).click();await p.waitForTimeout(900);dit(await p.evaluate(()=>{const v=document.querySelector('#film'),t=v.currentTime;v.pause();return t>+document.querySelectorAll('#reperes button')[3].dataset.t}),T('repere du film'));
 const tr=p.locator('#transcription button');if(await tr.count()){await tr.nth(5).click();await p.waitForTimeout(1200);dit(await p.evaluate(()=>{const v=document.querySelector('#film'),b=[...document.querySelectorAll('#transcription button')];v.pause();return v.webkitAudioDecodedByteCount>0&&!v.muted&&v.textTracks[0].cues.length===b.length&&b[5].hasAttribute('aria-current')}),T('voix, sous-titres et transcription'))}else console.log('     (film sans voix off)');
 await p.click('#atelier');
 await p.waitForFunction(()=>document.querySelector('#gestes [aria-current]'),null,{timeout:5000});
 dit(await p.evaluate(n=>{
   const v=document.querySelector('#film'),a=document.querySelectorAll('#gestes button');
   v.pause();
   const l=[...document.querySelectorAll('#transcription button')].find(b=>+b.dataset.t>=+a[0].dataset.t&&+b.dataset.t<+[...document.querySelectorAll('#reperes button')].at(-1).dataset.t);
   const dit=document.querySelector('#transcription [aria-current]');   // la phrase d'avant l'atelier ne doit pas rester
   return a.length===n && v.currentTime>=+a[0].dataset.t && (!dit||l&&+dit.dataset.t>=+a[0].dataset.t) && [...v.textTracks[0]?.activeCues||[]].every(c=>c.startTime>=+a[0].dataset.t)
 },require('../media/timelapse.json').atelier.length),T('atelier accessible sans sous-titres résiduels'));
 if(await p.evaluate(()=>/reprend pour la conclusion/.test(document.body.innerText)))console.log('     (atelier sans voix off)');
 else{await p.locator('#gestes').evaluate(e=>e.open=true);await p.locator('#gestes button').nth(10).click();await p.waitForTimeout(1500);
  dit(await p.evaluate(()=>{const v=document.querySelector('#film'),g=document.querySelectorAll('#gestes button')[10],n=v.webkitAudioDecodedByteCount;v.pause();const c=v.textTracks[0].activeCues[0],d=document.querySelector('#transcription [aria-current]');return n>0&&c&&c.startTime>=+g.dataset.t&&d&&d.textContent===c.text}),T('atelier : voix, sous-titre et transcription d’accord'));await p.locator('#gestes').evaluate(e=>e.open=false)}
 await p.evaluate(()=>{const v=document.querySelector('#film'),g=document.querySelectorAll('#gestes button')[1];document.querySelector('#pause-atelier').checked=true;v.textTracks[0]&&(v.textTracks[0].mode='showing');v.pause();v.currentTime=+g.dataset.t-1.2});await p.waitForTimeout(400);
 await p.evaluate(()=>document.querySelector('#film').play());await p.waitForFunction(()=>document.querySelector('#film').paused,null,{timeout:8000});await p.waitForTimeout(200);
 dit(await p.evaluate(()=>{const v=document.querySelector('#film'),t=+document.querySelectorAll('#gestes button')[1].dataset.t;return v.currentTime>=t&&[...v.textTracks[0]?.activeCues||[]].every(c=>c.startTime>=t)}),T('pause entre gestes : pas de sous-titre du geste précédent'));
 await p.evaluate(()=>document.querySelector('#film').play());await p.waitForTimeout(1500);
 dit(await p.evaluate(()=>{const v=document.querySelector('#film'),g=[...document.querySelectorAll('#gestes button')].map(b=>+b.dataset.t),c=v.textTracks[0]?.activeCues[0],joue=!v.paused;v.pause();const voix=[...document.querySelectorAll('#transcription button')].some(b=>+b.dataset.t>=g[1]&&+b.dataset.t<g[2]);document.querySelector('#pause-atelier').checked=false;if(v.textTracks[0])v.textTracks[0].mode='hidden';return joue&&(!voix||c&&c.startTime>=g[1]&&c.startTime<g[2])}),T('reprise après la pause, avec le bon sous-titre'));
 // video du boitier
 dit(await p.evaluate(async()=>{const v=document.querySelector('#film-boitier');if(v.readyState<1){v.load();await new Promise(r=>v.onloadedmetadata=r)}return !v.autoplay&&v.videoWidth===1280?v.duration:0}).then(d=>Math.abs(d-require('../media/boitier.json').duree)<.3),T('vidéo du boîtier : durée'));
 await p.locator('#reperes-boitier button').nth(9).click();await p.waitForTimeout(1300);
 dit(await p.evaluate(()=>{const v=document.querySelector('#film-boitier'),c=v.textTracks[0].activeCues[0],b=document.querySelector('#texte-boitier [aria-current]');v.pause();return v.webkitAudioDecodedByteCount>0&&document.querySelector('#film').paused&&document.querySelector('#reperes-boitier [aria-current]').textContent.startsWith('Monter')&&c&&b&&b.textContent===c.text}),T('vidéo du boîtier : chapitre, voix et sous-titre d’accord'));
 const consigne=()=>p.evaluate(()=>!document.querySelector('#consigne').hidden),avant=await consigne();
 await p.locator('#reperes button').first().click();await p.waitForTimeout(900);
 dit(avant&&!await consigne(),T('consigne masquée hors de l’atelier'));await p.evaluate(()=>document.querySelector('#film').pause());
 // trajet, anime puis non
 await p.click('#trajet [data-p="2"]');await p.waitForTimeout(5200);dit(await p.evaluate(()=>document.querySelector('#v2').classList.contains('ouv')&&!document.querySelector('#v1').classList.contains('ouv')&&document.querySelectorAll('#etapes button')[5].getAttribute('aria-pressed')==='true'),T('trajet vers la porte 2'));
 await p.click('#anim');await p.click('#trajet [data-p="1"]');dit(await p.evaluate(()=>document.querySelector('#v1').classList.contains('ouv')&&getComputedStyle(document.querySelector('#v1')).transitionDuration==='0s'),T('animations desactivees'));
 // carte cliquable : chaque repere, clic reel
 let n=0;for(const b of await p.locator('#carte button').all()){await b.click();if((await b.getAttribute('aria-pressed'))==='true'&&(await p.locator('#fiche p').innerText()).length>30)n++}dit(n===13,T('carte cliquable '+n+'/13'));
 dit(await p.evaluate(()=>{const r=[...document.querySelectorAll('#carte button')].map(b=>b.getBoundingClientRect());const t=[];r.forEach((a,i)=>r.forEach((b,j)=>i<j&&!(a.right<=b.left+1||b.right<=a.left+1||a.bottom<=b.top+1||b.bottom<=a.top+1)&&t.push(i+'/'+j)));window.ch=t.join(' ');return!t.length}),T('reperes sans chevauchement '+await p.evaluate(()=>window.ch)));
 // antenne
 await p.locator('#brins button').nth(2).click();dit((await p.locator('#brinfo').innerText()).match(/26\sdB/),T('coupe du brin'));
 // verdict
 dit((await p.locator('#verdict').innerText()).includes('Je ne commande pas'),T('verdict de depart : ne pas commander'));
 for(const k of ['t1','t2','t3','t4','t5a','t5b','u1']) await p.check('#c-'+k);dit((await p.locator('#verdict').innerText()).includes('Je ne commande pas'),T('verdict : une case manque'));await p.check('#c-ech');dit((await p.locator('#verdict').innerText()).startsWith('Je commande'),T('verdict : tout est coche'));
 // quiz au clavier pour le premier, erreur puis correction
 await p.locator('form[data-q="1"] input[value="1"]').first().focus();await p.keyboard.press('Space');dit((await p.locator('form[data-q="1"]').innerText()).includes('Pas tout à fait'),T('quiz : erreur signalee, au clavier'));
 for(const f of await p.locator('form.quiz').all())for(const x of await f.locator('fieldset').all())await x.locator('input[value="0"]').check();
 dit(await p.locator('nav a.ok').count()===7,T('7 quiz reussis'));dit(await p.locator('.sec').count()>=5&&await p.evaluate(()=>[...document.querySelectorAll('.sec')].every(e=>e.offsetHeight>0&&!e.closest('details'))),T('consignes de securite toujours visibles'));
 await p.reload();dit(await p.locator('nav a.ok').count()===7&&await p.isChecked('#c-ech')&&(await p.innerText('#anim')).includes('non'),T('progression gardee'));
 // parcours complet au clavier
 await p.evaluate(()=>{document.activeElement.blur();scrollTo(0,0)});const vus=new Set;let prem;for(let i=0;i<500;i++){await p.keyboard.press('Tab');const k=await p.evaluate(()=>{const e=document.activeElement;if(e===document.body)return null;e.dataset.tab??=Math.random();return e.dataset.tab});if(!k||(vus.size>5&&k===prem))break;prem??=k;vus.add(k)}
 const att=await p.evaluate(()=>{const g=new Set;return[...document.querySelectorAll('a[href],button,input,video')].filter(e=>e.checkVisibility()&&(e.type!=='radio'||!g.has(e.name)&&g.add(e.name))).length});dit(vus.size>=att,T(`clavier : ${vus.size} arrets pour ${att} commandes`));
 // tailles de texte et contraste
 const pb=await p.evaluate(()=>{const L=c=>{const v=c.map(x=>(x/=255)<=.03928?x/12.92:((x+.055)/1.055)**2.4);return .2126*v[0]+.7152*v[1]+.0722*v[2]},P=s=>(s.match(/[\d.]+/g)||[]).map(Number),r=[];const t=document.createTreeWalker(document.body,4);while(t.nextNode()){const e=t.currentNode.parentElement;if(!t.currentNode.data.trim()||e.closest('script,svg,nav,.saut')||!e.offsetParent)continue;const s=getComputedStyle(e);let b=e,f;while(b&&(f=P(getComputedStyle(b).backgroundColor),f.length===4&&f[3]===0))b=b.parentElement;const a=L(P(s.color)),c=L((f||[255,255,255]).slice(0,3)),k=(Math.max(a,c)+.05)/(Math.min(a,c)+.05);if(k<4.5||parseFloat(s.fontSize)<11)r.push(e.textContent.trim().slice(0,30)+' '+k.toFixed(1)+' '+s.fontSize)}return[...new Set(r)]});dit(!pb.length,T('contraste et taille du texte '+pb.slice(0,6).join(' | ')));
 if(out){fs.mkdirSync(out,{recursive:true});await p.evaluate(()=>localStorage.clear());await p.reload();for(const i of await p.locator('img').all())await i.scrollIntoViewIfNeeded();await p.evaluate(()=>scrollTo(0,0));await p.addStyleTag({content:'nav{position:static!important}'});await p.screenshot({path:`${out}/${w}-0.png`});for(let i=1;i<=7;i++)await p.locator('#n'+i).screenshot({path:`${out}/${w}-n${i}.png`});for(const k of ['regles','fin','glossaire','photos'])await p.locator('#'+k).screenshot({path:`${out}/${w}-${k}.png`})}
 dit(!err.length,T('console sans erreur '+err.slice(0,4).join(' | ')));dit(!req.length,T('aucune requete reseau '+req.slice(0,3).join(' ')));await ctx.close()}
// mouvement reduit demande par le systeme
const c=await nav.newContext({reducedMotion:'reduce'}),q=await c.newPage();await q.goto('file://'+page_);dit((await q.innerText('#anim')).includes('non'),'mouvement reduit respecte');
await nav.close();console.log(ko?ko+' ECHEC(S)':'TOUT EST BON');process.exit(ko?1:0)})();
