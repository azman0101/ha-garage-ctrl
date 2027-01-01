# B2 – Table de connexions (générée, ne pas éditer)

Produite par `scripts/gen_docs.py` à partir de `scripts/circuit.py`.

## Par composant

### USB-C, CC, ESD, DETECTION VBUS

| Réf. | Valeur | Broche → net | Rôle |
|---|---|---|---|
| J1 | USB-C 16P | A1→GND, A12→GND, B1→GND, B12→GND, A4→VBUS, A9→VBUS, B4→VBUS, B9→VBUS, A5→CC1, B5→CC2, A6→USB_DP, B6→USB_DP, A7→USB_DM, B7→USB_DM, A8→NC, B8→NC, S1→GND | USB-C 2.0 : charge et flashage natif |
| R1 | 5.1k | 1→CC1, 2→GND | Pull-down CC1 (role UFP) |
| R2 | 5.1k | 1→CC2, 2→GND | Pull-down CC2 (role UFP) |
| U4 | USBLC6-2SC6 | 1→USB_DM, 2→GND, 3→USB_DP, 4→USB_DP, 5→VBUS, 6→USB_DM | Protection ESD D+/D- |
| R9 | 100k | 1→VBUS, 2→VBUS_DET | Detection USB (haut) |
| R10 | 150k | 1→VBUS_DET, 2→GND | Detection USB (bas) |

### CHARGE LiPo 1S - 196 mA

| Réf. | Valeur | Broche → net | Rôle |
|---|---|---|---|
| C1 | 4.7uF | 1→VBUS, 2→GND | Entree chargeur |
| U2 | MCP73831T-2ACI/OT | 1→CHG_STAT, 2→GND, 3→VBAT, 4→VBUS, 5→CHG_PROG | Chargeur Li-ion 1S 4,20 V |
| R3 | 5.1k | 1→CHG_PROG, 2→GND | Courant de charge 196 mA (10k = 100 mA) |
| C2 | 4.7uF | 1→VBAT, 2→GND | Sortie chargeur |
| R4 | 1k | 1→VBUS, 2→CHG_LED | Limitation LED charge |
| D1 | CHARGE rouge | 1→CHG_STAT, 2→CHG_LED | LED de charge (alimentee par VBUS) |
| J2 | LiPo 1S | 1→VBAT, 2→GND | Batterie LiPo 1S avec protection (PCM) ; broche 1 = + |

### LDO 3V3

| Réf. | Valeur | Broche → net | Rôle |
|---|---|---|---|
| U3 | AP2112K-3.3TRG1 | 1→VBAT, 2→GND, 3→VBAT, 4→NC, 5→REG_3V3 | 600 mA, EN sur VIN, broche 4 libre |
| C3 | 10uF | 1→VBAT, 2→GND | Entree LDO |
| C4 | 10uF | 1→REG_3V3, 2→GND | Sortie LDO avant JP1 |
| JP1 (non monté) | OPEN | 1→REG_3V3, 2→+3V3 | Fermer hors tension apres essai a vide |
| TP1 (non monté) | VBUS | 1→VBUS | Cuivre nu |
| TP2 (non monté) | VBAT | 1→VBAT | Cuivre nu |
| TP3 (non monté) | REG_3V3 | 1→REG_3V3 | Cuivre nu |
| TP4 (non monté) | GND | 1→GND | Cuivre nu |
| TP5 (non monté) | +3V3 | 1→+3V3 | Cuivre nu |

### MESURE BATTERIE (fuite nulle au repos)

| Réf. | Valeur | Broche → net | Rôle |
|---|---|---|---|
| Q1 | AO3401A | 1→VSENSE_G, 2→VBAT, 3→VBAT_SW | Interrupteur haut du pont |
| Q2 | BSS138 | 1→VBAT_EN, 2→GND, 3→VSENSE_G | Commande de Q1 (VBAT > 3,3 V) |
| R5 | 1M | 1→VBAT, 2→VSENSE_G | Pull-up de grille Q1 (bloque au repos) |
| R6 | 1M | 1→VBAT_EN, 2→GND | Pull-down VBAT_EN (veille) |
| R7 | 220k | 1→VBAT_SW, 2→VBAT_ADC | Pont 1:2 (haut) |
| R8 | 220k | 1→VBAT_ADC, 2→GND | Pont 1:2 (bas) |
| C7 | 100nF | 1→VBAT_ADC, 2→GND | Reservoir ADC |

### ESP32-H2-WROOM-02C

| Réf. | Valeur | Broche → net | Rôle |
|---|---|---|---|
| U1 | ESP32-H2-WROOM-02C-H4S | 1→+3V3, 2→EN, 3→NC, 4→NC, 5→RF_ASK, 6→RF_PWR_N, 7→IO8, 8→BOOT, 9→GND, 10→LED_STAT, 11→NC, 12→NC, 13→GND, 14→NC, 15→NC, 16→NC, 17→NC, 18→NC, 19→NC, 20→IO25, 21→RXD0, 22→TXD0, 23→USB_DM, 24→USB_DP, 25→VBUS_DET, 26→NC, 27→VBAT_ADC, 28→VBAT_EN, 29→GND | Module Thread/BLE a demi-trous, flash 4 Mo |
| C5 | 10uF | 1→+3V3, 2→GND | Reserve locale module |
| C6 | 100nF | 1→+3V3, 2→GND | Decouplage module |
| R11 | 10k | 1→+3V3, 2→IO8 | Strapping IO8 = 1 (mode telechargement) |
| R12 | 10k | 1→+3V3, 2→BOOT | Pull-up BOOT / bouton utilisateur |
| R19 | 10k | 1→IO25, 2→GND | Strapping IO25 (ne pas laisser flottant) |
| SW1 | RESET | 1→EN, 2→GND | Reset (RC 10k/1uF interne au module) |
| SW2 | BOOT | 1→BOOT, 2→GND | Boot / bouton utilisateur (reveil LP GPIO9) |
| R13 | 1k | 1→LED_STAT, 2→LED_A | Limitation LED statut |
| D2 | STATUT rouge | 1→GND, 2→LED_A | LED de statut |
| J4 (non monté) | UART 3V3 | 1→TXD0, 2→RXD0, 3→GND, 4→+3V3 | UART secours 3V3 reference seule |

### EMETTEUR OOK 433.92 MHz

| Réf. | Valeur | Broche → net | Rôle |
|---|---|---|---|
| R20 | 10R | 1→RF_SW, 2→VDD_RF | Limite le courant de charge C8 a la commutation de Q3 |
| C8 | 10uF | 1→VDD_RF, 2→GND | Reserve locale U5 |
| Q3 | AO3401A | 1→RF_PWR_N, 2→+3V3, 3→RF_SW | Coupure alimentation emetteur (2 mA sinon) |
| R14 | 100k | 1→+3V3, 2→RF_PWR_N | Pull-up de grille Q3 (RF coupee en veille) |
| C9 | 100nF | 1→VDD_RF, 2→GND | Decouplage emetteur |
| C10 | 100pF | 1→VDD_RF, 2→GND | Decouplage RF |
| U5 | MICRF113YM6-TR | 1→PA_OUT, 2→GND, 3→VDD_RF, 4→XOUT, 5→XIN, 6→RF_ASK | Emetteur OOK 433,92 MHz +10 dBm (compatible SYN115/F115) |
| R15 | 100k | 1→RF_ASK, 2→GND | Pull-down ASK |
| Y1 | 13.56MHz | 1→XIN, 2→XOUT | Quartz 49SB-SMD 7x4,1 mm 13,56 MHz = 433,92/32, CL 20 pF |
| C11 | 33pF | 1→XIN, 2→GND | Charge quartz (CL 20 pF) |
| C12 | 33pF | 1→XOUT, 2→GND | Charge quartz (CL 20 pF) |
| R16 | 0R | 1→VDD_RF, 2→VPA | Reglage puissance (0R=+10 ; 100R=+8,6 ; 1k=-3 dBm) |
| L1 | 470nH | 1→VPA, 2→PA_OUT | Self de choc du PA |
| C13 | 1.8pF | 1→PA_OUT, 2→MATCH | Adaptation PA (C0G +/-0,25 pF) |
| L2 | 82nH | 1→MATCH, 2→RF50 | Adaptation PA + passe-bas |
| C14 | 6.8pF | 1→RF50, 2→GND | Adaptation PA + passe-bas |

### SELECTION ANTENNE + PI

| Réf. | Valeur | Broche → net | Rôle |
|---|---|---|---|
| R17 | 0R | 1→RF50, 2→PI_IN | Selection antenne PCB (monte par defaut) |
| R18 (non monté) | 0R | 1→RF50, 2→ANT_WIRE | Selection antenne filaire (monter R17 OU R18) |
| C15 | 5.6pF | 1→PI_IN, 2→GND | Pi passe-bas / accord antenne, shunt entree |
| L3 | 15nH | 1→PI_IN, 2→ANT_FEED | Pi passe-bas / accord antenne, serie |
| C16 | 5.6pF | 1→ANT_FEED, 2→GND | Pi passe-bas / accord antenne, shunt sortie |
| AE1 | IFA meandre 433,92 | 1→ANT_FEED, 2→GND | Antenne imprimee |
| J3 (non monté) | FIL 17,3 cm | 1→ANT_WIRE, 2→GND | Antenne filaire quart d onde / coax de mesure |

## Par net

| Net | Broches |
|---|---|
| +3V3 | JP1.2, TP5.1, U1.1, C5.1, C6.1, R11.1, R12.1, J4.4, Q3.2, R14.1 |
| ANT_FEED | L3.2, C16.1, AE1.1 |
| ANT_WIRE | R18.2, J3.1 |
| BOOT | U1.8, R12.2, SW2.1 |
| CC1 | J1.A5, R1.1 |
| CC2 | J1.B5, R2.1 |
| CHG_LED | R4.2, D1.2 |
| CHG_PROG | U2.5, R3.1 |
| CHG_STAT | U2.1, D1.1 |
| EN | U1.2, SW1.1 |
| GND | J1.A1, J1.A12, J1.B1, J1.B12, J1.S1, R1.2, R2.2, U4.2, R10.2, C1.2, U2.2, R3.2, C2.2, J2.2, U3.2, C3.2, C4.2, TP4.1, Q2.2, R6.2, R8.2, C7.2, U1.9, U1.13, U1.29, C5.2, C6.2, R19.2, SW1.2, SW2.2, D2.1, J4.3, C8.2, C9.2, C10.2, U5.2, R15.2, C11.2, C12.2, C14.2, C15.2, C16.2, AE1.2, J3.2 |
| IO25 | U1.20, R19.1 |
| IO8 | U1.7, R11.2 |
| LED_A | R13.2, D2.2 |
| LED_STAT | U1.10, R13.1 |
| MATCH | C13.2, L2.1 |
| PA_OUT | U5.1, L1.2, C13.1 |
| PI_IN | R17.2, C15.1, L3.1 |
| REG_3V3 | U3.5, C4.1, JP1.1, TP3.1 |
| RF50 | L2.2, C14.1, R17.1, R18.1 |
| RF_ASK | U1.5, U5.6, R15.1 |
| RF_PWR_N | U1.6, Q3.1, R14.2 |
| RF_SW | R20.1, Q3.3 |
| RXD0 | U1.21, J4.2 |
| TXD0 | U1.22, J4.1 |
| USB_DM | J1.A7, J1.B7, U4.1, U4.6, U1.23 |
| USB_DP | J1.A6, J1.B6, U4.3, U4.4, U1.24 |
| VBAT | U2.3, C2.1, J2.1, U3.1, U3.3, C3.1, TP2.1, Q1.2, R5.1 |
| VBAT_ADC | R7.2, R8.1, C7.1, U1.27 |
| VBAT_EN | Q2.1, R6.1, U1.28 |
| VBAT_SW | Q1.3, R7.1 |
| VBUS | J1.A4, J1.A9, J1.B4, J1.B9, U4.5, R9.1, C1.1, U2.4, R4.1, TP1.1 |
| VBUS_DET | R9.2, R10.1, U1.25 |
| VDD_RF | R20.2, C8.1, C9.1, C10.1, U5.3, R16.1 |
| VPA | R16.2, L1.1 |
| VSENSE_G | Q1.1, Q2.3, R5.2 |
| XIN | U5.5, Y1.1, C11.1 |
| XOUT | U5.4, Y1.2, C12.1 |
