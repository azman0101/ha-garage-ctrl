#!/usr/bin/env python3
"""Alimentation de la carte Rev D : rail 3,3 V, branchement a chaud et echauffement du regulateur.
Modele comportemental, d'apres les fiches : ce n'est pas une mesure. Code de retour 1 si une limite est depassee."""
import re,subprocess as sp,sys,tempfile
bad=False
def ngspice(txt,noms):
    with tempfile.NamedTemporaryFile('w',suffix='.cir') as f:
        f.write(txt); f.flush(); s=sp.run(['ngspice','-b',f.name],capture_output=True,text=True).stdout
    r=[re.search(rf'^{n}\s*=\s*([-0-9.eE+]+)',s,re.M) for n in noms]
    if not all(r): sys.exit(s)
    return [float(x[1]) for x in r]
def verdict(ok,t):
    global bad; bad|=not ok; print('ok   ' if ok else 'ECHEC',t)

# --- 1. rail 3,3 V. Pire cas : chargeur a 4,75 V, cable 0,5 ohm, F1 a sa resistance maximale (0,5 ohm),
# LDL1117 a sa chute maximale (0,6 V a 1,2 A = 0,5 ohm), condensateurs a 80 % de leur valeur (polarisation).
RAIL='''* rail 3,3 V
Vusb b 0 4.75
Rc b v5 {rs}
C1 v5 0 3.5u
C3 v5 0 0.9u
Vref ref 0 3.3
Gea 0 g ref out 1m
Rg g 0 1meg
Cg g 0 0.8n
Dg1 g gmax dcl
Vgmax gmax 0 1
Dg2 0 g dcl
.model dcl d(n=0.05 is=1e-12)
Bp v5 out I = min(max(v(g),0)*2, max(v(v5)-v(out),0)/0.5)
C4 out c4 8u
R4 c4 0 5m
Rt out vm 0.05
C5 vm c5 8u
R5 c5 0 5m
C6 vm 0 100n
Icpu vm 0 pwl(0 0 100u {repos}m)
Itx vm 0 pulse(0 {pas}m 5m 5u 5u 4m 20m)
* Q3 (60 mohm) branche C9 a 12 ms, puis OOK 320 us
S1 vm vr sw 0 swon
Vsw sw 0 pulse(0 1 12m 1u 1u 7m 1)
.model swon sw(vt=0.5 vh=0.1 ron=0.06 roff=100meg)
Cr vr 0 0.1u
Iook vr 0 pulse(0 12.5m 14m 2u 2u 320u 960u)
.tran 1u 19m uic
.ic v(out)=3.3 v(vm)=3.3 v(v5)=4.7 v(g)=0.02 v(c4)=0 v(c5)=0
.control
run
meas tran vtx min v(vm) from=5m to=9m
meas tran vrf min v(vm) from=11.9m to=13m
meas tran v5 min v(v5) from=5m to=9m
quit
.endc
.end
'''
REPOS=94   # mA : reception Thread (73, processeur au repos) + processeur actif a 160 MHz (38 au lieu de 17)
for nom,pic in (('Thread a 12 dBm',185),('Thread a 19 dBm',302),('Wi-Fi 802.11b a 20,5 dBm',382)):
    vtx,vrf,v5=ngspice(RAIL.format(rs=1.0,repos=REPOS,pas=pic+15-REPOS),('vtx','vrf','v5'))   # +15 : emetteur 433 et LED en meme temps
    verdict(min(vtx,vrf)>=3.0,f'{nom}, {pic}+15 mA : rail {vtx:.3f} V, mise sous tension de l\'emetteur {vrf:.3f} V (minimum 3,0), entree {v5:.2f} V')

# --- 2. branchement a chaud : cable 1 uH, resistances au plus bas, condensateurs a 60 %
CHAUD='''* branchement a chaud
V1 a 0 pulse(0 5.5 1u 50n 50n 1 2)
Lc a b 1u
Rc b c 0.1
Rf c v5 0.09
C1 v5 x 2.8u
Rx x 0 5m
C3 v5 0 0.6u
{tvs}
.model tvs d(bv=6.4 ibv=10m rs=0.13 is=1e-12 cjo=1n)
.tran 10n 200u uic
.control
run
meas tran vpic max v(v5)
quit
.endc
.end
'''
avec,sans=(ngspice(CHAUD.format(tvs=t),('vpic',))[0] for t in ('D3 0 v5 tvs',''))
verdict(avec<18,f'branchement a chaud sous 5,5 V : pic de {avec:.1f} V avec D3, {sans:.1f} V sans (regulateur : 18 V, condensateurs : 25 V)')

# --- 3. echauffement : LDL1117 en SOT-223, 120 C/W jonction-air, 5,25 V en entree
RTH,VIN,AIR=120,5.25,50
t=lambda i: RTH*(VIN-3.3)*i/1000
verdict(AIR+t(REPOS)<=125,f'ecoute permanente, {REPOS} mA : {(VIN-3.3)*REPOS/1000:.2f} W, +{t(REPOS):.0f} C, soit {AIR+t(REPOS):.0f} C dans un air a {AIR} C (maximum 125)')
imax=(125-AIR)/RTH/(VIN-3.3)*1000
verdict(imax>1.5*REPOS,f'courant moyen admissible a {AIR} C : {imax:.0f} mA')
print(f'      consommation a la prise, ecoute permanente : {5*REPOS/1000:.2f} W, {5*REPOS/1e6*8760:.1f} kWh par an, hors pertes du chargeur')
sys.exit(bad)
