"""Carte Rev D : source unique des composants, des liaisons et de la BOM.
La partie radio (RF, ANT) garde les reperes et les valeurs de la carte B.1."""
import uuid
R='Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'
C='Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
L='Inductor_SMD:L_0805_2012Metric_Pad1.05x1.20mm_HandSolder'
LED='LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder'
SOT='Package_TO_SOT_SMD:SOT-223-3_TabPin2'; SOD='Diode_SMD:D_SOD-123F'
S23='Package_TO_SOT_SMD:SOT-23_Handsoldering'
S6='Package_TO_SOT_SMD:SOT-23-6_Handsoldering'
NC=None
P=[]   # ref, lib symbole, valeur, empreinte, {broche:net}, bloc, MPN, LCSC, role, DNP
def add(ref,sym,val,fp,pins,blk,mpn='',lcsc='',role='',dnp=False):
    P.append(dict(ref=ref,sym=sym,val=val,fp=fp,pins={str(k):v for k,v in pins.items()},blk=blk,mpn=mpn,lcsc=lcsc,role=role,dnp=dnp))
R_=lambda ref,val,a,b,blk,mpn,lcsc,role,dnp=False: add(ref,'Device:R',val,R,{1:a,2:b},blk,mpn,lcsc,role,dnp)
C_=lambda ref,val,a,b,blk,mpn,lcsc,role,dnp=False: add(ref,'Device:C',val,C,{1:a,2:b},blk,mpn,lcsc,role,dnp)
L_=lambda ref,val,a,b,blk,mpn,lcsc,role,dnp=False: add(ref,'Device:L',val,L,{1:a,2:b},blk,mpn,lcsc,role,dnp)
G='GND'; V='+3V3'
R51=('0805W8F5101T5E','C27834'); R10K=('0805W8F1002T5E','C17414'); R1K=('0805W8F1001T5E','C17513')
R100K=('0805W8F1003T5E','C149504')
R0=('0805W8F0000T5E','C17477')
C10U=('CL21A106KAYNNNE','C15850'); C4U7=('CL21A475KAQNNNE','C1779'); C1U=('CL21B105KBFNNNE','C28323')
C100N=('CC0805KRX7R9BB104','C49678'); C100P=('CL21C101JBANNNC','C1790')
# --- entree USB ---
add('J1','Connector:USB_C_Receptacle_USB2.0_16P','USB-C 16P','Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',
 dict(A1=G,A12=G,B1=G,B12=G,A4='VBUS',A9='VBUS',B4='VBUS',B9='VBUS',A5='CC1',B5='CC2',A6='USB_DP',B6='USB_DP',A7='USB_DM',B7='USB_DM',A8=NC,B8=NC,S1=G),
 'USB','TYPE-C-31-M-12','C165948','USB-C 2.0 : alimentation et chargement du firmware')
R_('R1','5.1k','CC1',G,'USB',*R51,'CC1 : demande 5 V au chargeur')
R_('R2','5.1k','CC2',G,'USB',*R51,'CC2 : demande 5 V au chargeur')
add('F1','Device:Polyfuse','0.75A','Fuse:Fuse_1206_3216Metric',{1:'VBUS',2:'V5'},'USB','1206L075/24NR','C7542952','Fusible rearmable, 0,75 A tenus et 1,5 A de declenchement a 25 C')
add('D3','Diode:SMF5V0A','SMF5.0A',SOD,{1:'V5',2:G},'USB','SMF5.0A','C19077497','Ecrete les surtensions au branchement ; broche 1 = cathode')
add('U4','Power_Protection:USBLC6-2SC6','USBLC6-2SC6',S6,{1:'USB_DM',2:G,3:'USB_DP',4:'USB_DP',5:'V5',6:'USB_DM'},'USB','USBLC6-2SC6','C2827654','Protection ESD D+/D-')
C_('C1','4.7uF','V5',G,'USB',*C4U7,'Reserve 5 V (10 uF au plus sur VBUS)')
# --- regulateur ---
add('U3','Regulator_Linear:LD1117S33TR_SOT223','LDL1117S33R',SOT,{1:G,2:V,3:'V5'},'LDO','LDL1117S33R','C435835','Regulateur 3,3 V 1,2 A, accepte 18 V en entree')
C_('C3','1uF','V5',G,'LDO',*C1U,'Entree du regulateur')
C_('C4','10uF',V,G,'LDO',*C10U,'Sortie du regulateur')
# --- MCU ---
add('U1','garage:ESP32-C6-WROOM-1','ESP32-C6-WROOM-1-N8','garage:ESP32-C6-WROOM-1',
 {1:G,2:V,3:'EN',4:NC,5:NC,6:NC,7:NC,8:NC,9:NC,10:'IO8',11:'RF_ASK',12:'RF_PWR_N',13:'USB_DM',14:'USB_DP',
  15:'BOOT',16:'LED_STAT',17:NC,18:NC,19:NC,20:NC,21:NC,22:NC,23:NC,24:'RXD0',25:'TXD0',26:NC,27:NC,28:G,29:G},
 'MCU','ESP32-C6-WROOM-1-N8','C5366877','Module Thread et Wi-Fi, flash 8 Mo')
C_('C5','10uF',V,G,'MCU',*C10U,'Reserve locale du module')
C_('C6','100nF',V,G,'MCU',*C100N,'Decouplage du module')
R_('R20','10k',V,'EN','MCU',*R10K,'Retard de demarrage (haut)')
C_('C17','1uF','EN',G,'MCU',*C1U,'Retard de demarrage : 10 ms avec R20')
R_('R11','10k',V,'IO8','MCU',*R10K,'IO8 = 1 : mode telechargement possible')
R_('R12','10k',V,'BOOT','MCU',*R10K,'IO9 = 1 : demarrage normal')
add('SW1','Switch:SW_Push','RESET','Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A',{1:'EN',2:G},'MCU','TS-1187A-B-A-B','C318884','Redemarrage')
add('SW2','Switch:SW_Push','BOOT','Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A',{1:'BOOT',2:G},'MCU','TS-1187A-B-A-B','C318884','Commande des portes et mode telechargement')
R_('R13','1k','LED_STAT','LED_A','MCU',*R1K,'Limitation LED statut')
add('D2','Device:LED','STATUT rouge',LED,{1:G,2:'LED_A'},'MCU','NCD0805R1','C84256','LED de statut')
add('J4','Connector:Conn_01x06_Pin','SECOURS','Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical',{1:V,2:G,3:'TXD0',4:'RXD0',5:'EN',6:'BOOT'},'MCU','PZ254V-11-06P','C492405','Chargement de secours par UART si l USB ne repond plus',True)
# --- RF ---
add('Q3','Transistor_FET:AO3401A','AO3401A',S23,{1:'RF_PWR_N',2:V,3:'VDD_RF'},'RF','AO3401A','C15127','Coupure alimentation emetteur (2 mA sinon)')
R_('R14','100k',V,'RF_PWR_N','RF',*R100K,'Pull-up de grille Q3 (RF coupee en veille)')
C_('C9','100nF','VDD_RF',G,'RF',*C100N,'Decouplage emetteur')
C_('C10','100pF','VDD_RF',G,'RF',*C100P,'Decouplage RF')
add('U5','garage:MICRF113','MICRF113YM6-TR',S6,{1:'PA_OUT',2:G,3:'VDD_RF',4:'XOUT',5:'XIN',6:'RF_ASK'},'RF','MICRF113YM6-TR','C481380','Emetteur OOK 433,92 MHz +10 dBm (compatible SYN115/F115)')
R_('R15','100k','RF_ASK',G,'RF',*R100K,'Pull-down ASK')
add('Y1','Device:Crystal','13.56MHz','garage:Crystal_49SB-SMD_7.0x4.1mm_HandSolder',{1:'XIN',2:'XOUT'},'RF','HY13560M49SBSMDOB1R30','C5265806','Quartz 49SB-SMD 7x4,1 mm 13,56 MHz = 433,92/32, CL 20 pF')
C_('C11','33pF','XIN',G,'RF','CC0805JRNPO9BN330','C107115','Charge quartz (CL 20 pF)')
C_('C12','33pF','XOUT',G,'RF','CC0805JRNPO9BN330','C107115','Charge quartz (CL 20 pF)')
R_('R16','0R','VDD_RF','VPA','RF',*R0,'Reglage puissance (0R=+10 ; 100R=+8,6 ; 1k=-3 dBm)')
L_('L1','470nH','VPA','PA_OUT','RF','LQW2BASR47J00L','C337959','Self de choc du PA')
C_('C13','1.8pF','PA_OUT','MATCH','RF','0805CG1R8C500NT','C1789','Adaptation PA (C0G +/-0,25 pF)')
L_('L2','82nH','MATCH','RF50','RF','AHW2012C-82NJTF','C6364713','Adaptation PA + passe-bas')
C_('C14','6.8pF','RF50',G,'RF','0805CG6R8C500NT','C1832','Adaptation PA + passe-bas')
# --- antennes ---
R_('R17','0R','RF50','PI_IN','ANT',*R0,'Selection antenne PCB (monte par defaut)')
R_('R18','0R','RF50','ANT_WIRE','ANT',*R0,'Selection antenne filaire (monter R17 OU R18)',True)
C_('C15','5.6pF','PI_IN',G,'ANT','CC0805CRNPO9BN5R6','C513555','Pi passe-bas / accord antenne, shunt entree')
L_('L3','15nH','PI_IN','ANT_FEED','ANT','AHW2012C-15NJTF','C6808028','Pi passe-bas / accord antenne, serie')
C_('C16','5.6pF','ANT_FEED',G,'ANT','CC0805CRNPO9BN5R6','C513555','Pi passe-bas / accord antenne, shunt sortie')
add('AE1','garage:ANT_IFA_433','IFA meandre 433,92','garage:ANT_IFA_Meander_433MHz',{1:'ANT_FEED',2:G},'ANT','(imprimee)','','Antenne imprimee')
add('J3','Connector:Conn_01x02_Pin','FIL 17,3 cm','garage:WirePad_1x02_GND',{1:'ANT_WIRE',2:G},'ANT','(fil cuivre 0,8-1 mm)','','Antenne filaire quart d onde / coax de mesure',True)
BLOCKS={'USB':'USB-C, FUSIBLE, SURTENSION, ESD','LDO':'5 V VERS 3,3 V','MCU':'ESP32-C6-WROOM-1','RF':'EMETTEUR OOK 433.92 MHz','ANT':'SELECTION ANTENNE + PI'}
MANUEL=set()                                                       # le fabricant pose tout
MONTEES=[c for c in P if c['lcsc'] and not c['dnp']]   # BOM et CPL
NOM='garage-gateway-usb'
# Correction JLCPCB : LCSC -> (rotation en degres sens trigo, decalage x, decalage y en mm dans le repere de l'empreinte).
# Releve le 2027-01-02 en superposant les pastilles KiCad a celles de la bibliotheque JLCEDA/EasyEDA. U1 : origine decalee de 3 mm.
JLC={'C165948':(0,0,1.575),'C2827654':(270,0,0),'C15127':(180,0,0),'C481380':(180,0,0),'C435835':(180,0,0),'C5366877':(0,0,-2.995)}
def uid(s):
    """UUID stable : relie chaque empreinte de la carte a son symbole du schema."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'ha-garage-usb/'+s))
def nets():
    n={}
    for c in P:
        for k,v in c['pins'].items():
            if v: n.setdefault(v,[]).append((c['ref'],k))
    return n
if __name__=='__main__':
    for k,v in sorted(nets().items()): print(k,v); assert len(v)>1,k
    print(len(P),'composants')
