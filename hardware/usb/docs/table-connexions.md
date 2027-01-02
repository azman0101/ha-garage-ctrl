# Table de connexions (générée, ne pas éditer)

Produite par `scripts/gen_docs.py` à partir de `scripts/circuit.py`.

## Par composant

### USB-C, FUSIBLE, SURTENSION, ESD

| Réf. | Valeur | Broche → net | Rôle |
|---|---|---|---|
| J1 | USB-C 16P | A1→GND, A12→GND, B1→GND, B12→GND, A4→VBUS, A9→VBUS, B4→VBUS, B9→VBUS, A5→CC1, B5→CC2, A6→USB_DP, B6→USB_DP, A7→USB_DM, B7→USB_DM, A8→NC, B8→NC, S1→GND | USB-C 2.0 : alimentation et chargement du firmware |
| R1 | 5.1k | 1→CC1, 2→GND | CC1 : demande 5 V au chargeur |
| R2 | 5.1k | 1→CC2, 2→GND | CC2 : demande 5 V au chargeur |
| F1 | 0.75A | 1→VBUS, 2→V5 | Fusible rearmable, 0,75 A tenus et 1,5 A de declenchement a 25 C |
| D3 | SMF5.0A | 1→V5, 2→GND | Ecrete les surtensions au branchement ; broche 1 = cathode |
| U4 | USBLC6-2SC6 | 1→USB_DM, 2→GND, 3→USB_DP, 4→USB_DP, 5→V5, 6→USB_DM | Protection ESD D+/D- |
| C1 | 4.7uF | 1→V5, 2→GND | Reserve 5 V (10 uF au plus sur VBUS) |

### 5 V VERS 3,3 V

| Réf. | Valeur | Broche → net | Rôle |
|---|---|---|---|
| U3 | LDL1117S33R | 1→GND, 2→+3V3, 3→V5 | Regulateur 3,3 V 1,2 A, accepte 18 V en entree |
| C3 | 1uF | 1→V5, 2→GND | Entree du regulateur |
| C4 | 10uF | 1→+3V3, 2→GND | Sortie du regulateur |

### ESP32-C6-WROOM-1

| Réf. | Valeur | Broche → net | Rôle |
|---|---|---|---|
| U1 | ESP32-C6-WROOM-1-N8 | 1→GND, 2→+3V3, 3→EN, 4→NC, 5→NC, 6→NC, 7→NC, 8→NC, 9→NC, 10→IO8, 11→RF_ASK, 12→RF_PWR_N, 13→USB_DM, 14→USB_DP, 15→BOOT, 16→LED_STAT, 17→NC, 18→NC, 19→NC, 20→NC, 21→NC, 22→NC, 23→NC, 24→RXD0, 25→TXD0, 26→NC, 27→NC, 28→GND, 29→GND | Module Thread et Wi-Fi, flash 8 Mo |
| C5 | 10uF | 1→+3V3, 2→GND | Reserve locale du module |
| C6 | 100nF | 1→+3V3, 2→GND | Decouplage du module |
| R20 | 10k | 1→+3V3, 2→EN | Retard de demarrage (haut) |
| C17 | 1uF | 1→EN, 2→GND | Retard de demarrage : 10 ms avec R20 |
| R11 | 10k | 1→+3V3, 2→IO8 | IO8 = 1 : mode telechargement possible |
| R12 | 10k | 1→+3V3, 2→BOOT | IO9 = 1 : demarrage normal |
| SW1 | RESET | 1→EN, 2→GND | Redemarrage |
| SW2 | BOOT | 1→BOOT, 2→GND | Commande des portes et mode telechargement |
| R13 | 1k | 1→LED_STAT, 2→LED_A | Limitation LED statut |
| D2 | STATUT rouge | 1→GND, 2→LED_A | LED de statut |
| J4 (non monté) | SECOURS | 1→+3V3, 2→GND, 3→TXD0, 4→RXD0, 5→EN, 6→BOOT | Chargement de secours par UART si l USB ne repond plus |

### EMETTEUR OOK 433.92 MHz

| Réf. | Valeur | Broche → net | Rôle |
|---|---|---|---|
| Q3 | AO3401A | 1→RF_PWR_N, 2→+3V3, 3→VDD_RF | Coupure alimentation emetteur (2 mA sinon) |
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
| +3V3 | U3.2, C4.1, U1.2, C5.1, C6.1, R20.1, R11.1, R12.1, J4.1, Q3.2, R14.1 |
| ANT_FEED | L3.2, C16.1, AE1.1 |
| ANT_WIRE | R18.2, J3.1 |
| BOOT | U1.15, R12.2, SW2.1, J4.6 |
| CC1 | J1.A5, R1.1 |
| CC2 | J1.B5, R2.1 |
| EN | U1.3, R20.2, C17.1, SW1.1, J4.5 |
| GND | J1.A1, J1.A12, J1.B1, J1.B12, J1.S1, R1.2, R2.2, D3.2, U4.2, C1.2, U3.1, C3.2, C4.2, U1.1, U1.28, U1.29, C5.2, C6.2, C17.2, SW1.2, SW2.2, D2.1, J4.2, C9.2, C10.2, U5.2, R15.2, C11.2, C12.2, C14.2, C15.2, C16.2, AE1.2, J3.2 |
| IO8 | U1.10, R11.2 |
| LED_A | R13.2, D2.2 |
| LED_STAT | U1.16, R13.1 |
| MATCH | C13.2, L2.1 |
| PA_OUT | U5.1, L1.2, C13.1 |
| PI_IN | R17.2, C15.1, L3.1 |
| RF50 | L2.2, C14.1, R17.1, R18.1 |
| RF_ASK | U1.11, U5.6, R15.1 |
| RF_PWR_N | U1.12, Q3.1, R14.2 |
| RXD0 | U1.24, J4.4 |
| TXD0 | U1.25, J4.3 |
| USB_DM | J1.A7, J1.B7, U4.1, U4.6, U1.13 |
| USB_DP | J1.A6, J1.B6, U4.3, U4.4, U1.14 |
| V5 | F1.2, D3.1, U4.5, C1.1, U3.3, C3.1 |
| VBUS | J1.A4, J1.A9, J1.B4, J1.B9, F1.1 |
| VDD_RF | Q3.3, C9.1, C10.1, U5.3, R16.1 |
| VPA | R16.2, L1.1 |
| XIN | U5.5, Y1.1, C11.1 |
| XOUT | U5.4, Y1.2, C12.1 |
