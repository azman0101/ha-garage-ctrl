"""Source unique du projet : composants, broches -> nets, BOM.
Placement : POS dans gen_pcb.py (carte) et gen_schematic.py (schema).
Utilise par gen_schematic.py (schema), gen_pcb.py (carte) et la BOM."""
import uuid
R='Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'
C='Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
L='Inductor_SMD:L_0805_2012Metric_Pad1.05x1.20mm_HandSolder'
LED='LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder'
S23='Package_TO_SOT_SMD:SOT-23_Handsoldering'
S5='Package_TO_SOT_SMD:SOT-23-5_HandSoldering'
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
R100K=('0805W8F1003T5E','C149504'); R1M=('0805W8F1004T5E','C17514'); R220K=('0805W8F2203T5E','C17556')
R150K=('0805W8F1503T5E','C17470'); R0=('0805W8F0000T5E','C17477')
C10U=('CL21A106KAYNNNE','C15850'); C4U7=('CL21A475KAQNNNE','C1779'); C1U=('CL21B105KBFNNNE','C28323')
C100N=('CC0805KRX7R9BB104','C49678'); C100P=('CL21C101JBANNNC','C1790')
# --- USB-C + charge ---
add('J1','Connector:USB_C_Receptacle_USB2.0_16P','USB-C 16P','Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12',
 dict(A1=G,A12=G,B1=G,B12=G,A4='VBUS',A9='VBUS',B4='VBUS',B9='VBUS',A5='CC1',B5='CC2',A6='USB_DP',B6='USB_DP',A7='USB_DM',B7='USB_DM',A8=NC,B8=NC,S1=G),
 'USB','TYPE-C-31-M-12','C165948','USB-C 2.0 : charge et flashage natif')
R_('R1','5.1k','CC1',G,'USB',*R51,'Pull-down CC1 (role UFP)')
R_('R2','5.1k','CC2',G,'USB',*R51,'Pull-down CC2 (role UFP)')
add('U4','Power_Protection:USBLC6-2SC6','USBLC6-2SC6',S6,{1:'USB_DM',2:G,3:'USB_DP',4:'USB_DP',5:'VBUS',6:'USB_DM'},'USB','USBLC6-2SC6','C2827654','Protection ESD D+/D-')
R_('R9','100k','VBUS','VBUS_DET','USB',*R100K,'Detection USB (haut)')
R_('R10','150k','VBUS_DET',G,'USB',*R150K,'Detection USB (bas)')
C_('C1','4.7uF','VBUS',G,'CHG',*C4U7,'Entree chargeur')
add('U2','Battery_Management:MCP73831-2-OT','MCP73831T-2ACI/OT',S5,{1:'CHG_STAT',2:G,3:'VBAT',4:'VBUS',5:'CHG_PROG'},'CHG','MCP73831T-2ACI/OT','C424093','Chargeur Li-ion 1S 4,20 V')
R_('R3','5.1k','CHG_PROG',G,'CHG',*R51,'Courant de charge 196 mA (10k = 100 mA)')
C_('C2','4.7uF','VBAT',G,'CHG',*C4U7,'Sortie chargeur')
R_('R4','1k','VBUS','CHG_LED','CHG',*R1K,'Limitation LED charge')
add('D1','Device:LED','CHARGE rouge',LED,{1:'CHG_STAT',2:'CHG_LED'},'CHG','NCD0805R1','C84256','LED de charge (alimentee par VBUS)')
add('J2','Connector:Conn_01x02_Pin','LiPo 1S','Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal',{1:'VBAT',2:G},'CHG','S2B-PH-K-S(LF)(SN)','C173752','Batterie LiPo 1S avec protection (PCM) ; broche 1 = +')
# --- LDO ---
add('U3','Regulator_Linear:AP2112K-3.3','AP2112K-3.3TRG1',S5,{1:'VBAT',2:G,3:'VBAT',4:NC,5:'REG_3V3'},'LDO','AP2112K-3.3TRG1','C51118','600 mA, EN sur VIN, broche 4 libre')
C_('C3','10uF','VBAT',G,'LDO',*C10U,'Entree LDO')
C_('C4','10uF','REG_3V3',G,'LDO',*C10U,'Sortie LDO avant JP1')
add('JP1','Jumper:SolderJumper_2_Open','OPEN','Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm',{1:'REG_3V3',2:V},'LDO',role='Fermer hors tension apres essai a vide',dnp=True)
for i,n in enumerate(['VBUS','VBAT','REG_3V3',G,V],1):
    add(f'TP{i}','Connector:TestPoint',n,'TestPoint:TestPoint_Pad_D1.5mm',{1:n},'LDO',role='Cuivre nu',dnp=True)
# --- mesure batterie ---
add('Q1','Transistor_FET:AO3401A','AO3401A',S23,{1:'VSENSE_G',2:'VBAT',3:'VBAT_SW'},'VSENSE','AO3401A','C15127','Interrupteur haut du pont')
add('Q2','Transistor_FET:BSS138','BSS138',S23,{1:'VBAT_EN',2:G,3:'VSENSE_G'},'VSENSE','BSS138','C7420339','Commande de Q1 (VBAT > 3,3 V)')
R_('R5','1M','VBAT','VSENSE_G','VSENSE',*R1M,'Pull-up de grille Q1 (bloque au repos)')
R_('R6','1M','VBAT_EN',G,'VSENSE',*R1M,'Pull-down VBAT_EN (veille)')
R_('R7','220k','VBAT_SW','VBAT_ADC','VSENSE',*R220K,'Pont 1:2 (haut)')
R_('R8','220k','VBAT_ADC',G,'VSENSE',*R220K,'Pont 1:2 (bas)')
C_('C7','100nF','VBAT_ADC',G,'VSENSE',*C100N,'Reservoir ADC')
# --- MCU ---
add('U1','garage:ESP32-H2-WROOM-02C','ESP32-H2-WROOM-02C-H4S','garage:ESP32-H2-WROOM-02C_HandSolder',
 {1:V,2:'EN',3:NC,4:NC,5:'RF_ASK',6:'RF_PWR_N',7:'IO8',8:'BOOT',9:G,10:'LED_STAT',11:NC,12:NC,13:G,14:NC,15:NC,16:NC,17:NC,18:NC,19:NC,
  20:'IO25',21:'RXD0',22:'TXD0',23:'USB_DM',24:'USB_DP',25:'VBUS_DET',26:NC,27:'VBAT_ADC',28:'VBAT_EN',29:G},
 'MCU','ESP32-H2-WROOM-02C-H4S','','Module Thread/BLE a demi-trous, flash 4 Mo')
C_('C5','10uF',V,G,'MCU',*C10U,'Reserve locale module')
C_('C6','100nF',V,G,'MCU',*C100N,'Decouplage module')
R_('R11','10k',V,'IO8','MCU',*R10K,'Strapping IO8 = 1 (mode telechargement)')
R_('R12','10k',V,'BOOT','MCU',*R10K,'Pull-up BOOT / bouton utilisateur')
R_('R19','10k','IO25',G,'MCU',*R10K,'Strapping IO25 (ne pas laisser flottant)')
add('SW1','Switch:SW_Push','RESET','Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A',{1:'EN',2:G},'MCU','TS-1187A-B-A-B','C318884','Reset (RC 10k/1uF interne au module)')
add('SW2','Switch:SW_Push','BOOT','Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A',{1:'BOOT',2:G},'MCU','TS-1187A-B-A-B','C318884','Boot / bouton utilisateur (reveil LP GPIO9)')
R_('R13','1k','LED_STAT','LED_A','MCU',*R1K,'Limitation LED statut')
add('D2','Device:LED','STATUT rouge',LED,{1:G,2:'LED_A'},'MCU','NCD0805R1','C84256','LED de statut')
add('J4','Connector:Conn_01x04_Pin','UART 3V3','Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical',{1:'TXD0',2:'RXD0',3:G,4:V},'MCU',role='UART secours 3V3 reference seule',dnp=True)
R_('R20','10R','RF_SW','VDD_RF','RF','0805W8F100JT5E','C17415','Limite le courant de charge C8 a la commutation de Q3')
C_('C8','10uF','VDD_RF',G,'RF',*C10U,'Reserve locale U5')
# --- RF ---
add('Q3','Transistor_FET:AO3401A','AO3401A',S23,{1:'RF_PWR_N',2:V,3:'RF_SW'},'RF','AO3401A','C15127','Coupure alimentation emetteur (2 mA sinon)')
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
BLOCKS={'USB':'USB-C, CC, ESD, DETECTION VBUS','CHG':'CHARGE LiPo 1S - 196 mA','LDO':'LDO 3V3','VSENSE':'MESURE BATTERIE (fuite nulle au repos)','MCU':'ESP32-H2-WROOM-02C','RF':'EMETTEUR OOK 433.92 MHz','ANT':'SELECTION ANTENNE + PI'}
# --- assemblage JLCPCB ---
MANUEL={'U1','J2'}   # soudes a la main
MONTEES=[c for c in P if c['lcsc'] and not c['dnp'] and c['ref'] not in MANUEL]   # posees par le fabricant : BOM, CPL, pochoir d'assemblage
# L'orientation zero de JLCPCB differe de celle de KiCad pour certains boitiers : LCSC -> (rotation en degres sens trigo,
# dx, dy en mm, repere empreinte, y vers le haut). Obtenu en superposant nos pastilles, numero par numero, a celles de la
# bibliotheque officielle JLCEDA/EasyEDA (https://easyeda.com, https://lceda.cn).
JLC={'C165948':(0,0,1.575),'C2827654':(270,0,0),'C424093':(270,0,0),'C51118':(270,0,0),'C15127':(180,0,0),'C7420339':(180,0,0),'C481380':(180,0,0)}
def uid(s):
    """UUID stable : relie chaque empreinte de la carte a son symbole du schema."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'ha-garage/'+s))
def nets():
    n={}
    for c in P:
        for k,v in c['pins'].items():
            if v: n.setdefault(v,[]).append((c['ref'],k))
    return n
if __name__=='__main__':
    for k,v in sorted(nets().items()): print(k,v); assert len(v)>1,k
    print(len(P),'composants')
