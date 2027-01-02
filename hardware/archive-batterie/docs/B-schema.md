# B – Schéma

> **Archive : carte B.1, sur batterie, à ne pas commander.** La carte suivie est la [Rev D](../../usb/README.md).

- Schéma lisible : [`schema.pdf`](schema.pdf) · fichier KiCad : `garage-gateway.kicad_sch`
- **Toutes les broches** : [`B2-table-connexions.md`](B2-table-connexions.md)

## Broches de l'ESP32-H2

| GPIO | Net | Fonction |
|---|---|---|
| IO10 | RF_ASK | Modulation OOK (périphérique RMT) |
| IO11 | RF_PWR_N | 0 = émetteur alimenté ; tiré à 1 en veille |
| IO12 | LED_STAT | LED de statut, active à 1 |
| IO9 | BOOT | Bouton utilisateur et mode téléchargement |
| IO8 | IO8 | Strapping, tiré à 1 |
| IO25 | IO25 | Strapping, tiré à 0 |
| IO1 | VBAT_ADC | Tension batterie ÷ 2 |
| IO0 | VBAT_EN | 1 = pont de mesure actif |
| IO3 | VBUS_DET | 1 = USB présent (3,0 V) |
| IO26 / IO27 | USB_DM / USB_DP | USB série/JTAG intégré |
| IO24 / IO23 | TXD0 / RXD0 | UART de secours (J4) |
| IO13 / IO14 | – | Libres, sur J4 |

## Valeurs clés

| Calcul | Résultat |
|---|---|
| Charge : 1000 / R3 = 1000 / 5,1 kΩ | 196 mA |
| Quartz : 2 × (20 pF − ~3,5 pF parasites) | 33 pF (C11, C12) |
| VBUS_DET : 5 V × 150 / 250 | 3,0 V |
| Mesure batterie : 4,2 V / 2 | 2,1 V ; attendre 60 ms après VBAT_EN |

## Règles imposées au firmware

1. Émission : `RF_PWR_N=0`, attendre 5 ms (la fiche du MICRF113 donne ~0,3 ms pour le quartz, 0,5 ms de blocage de sortie et moins de 1,25 ms avant le signal), trames sur `RF_ASK`, `RF_ASK=0`, puis `RF_PWR_N=1`. **Ne jamais mettre RF_ASK à 1 émetteur non alimenté.**
2. Désactiver la résistance de rappel USB quand `VBUS_DET=0`, sinon la carte réalimente VBUS par la protection ESD.
3. Refuser d'émettre et passer en deep sleep sous 3,4 V.
4. Sans batterie, le démarrage sur USB seul n'est pas garanti : l'alimentation passe par le chargeur, limité à 196 mA. Voir [Charge et USB](A-architecture-bom.md#charge-et-usb).
