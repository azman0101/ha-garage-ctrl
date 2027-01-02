# A – Architecture et nomenclature

> **Archive : carte B.1, sur batterie, à ne pas commander.** La carte suivie est la [Rev D](../../usb/README.md).

```
USB-C 16P ─ESD─ D+/D- ───────────────┐
   │VBUS                             │
MCP73831 (196 mA) ─ LiPo 1S ─ MCP1700 3V3 ─ ESP32-H2-WROOM-02C ─ Thread 2,4 GHz (antenne du module)
                        │                      │ ASK        │ RF_PWR_N
                 pont commuté ADC              ▼            ▼
                                        MICRF113 ◄── Q3 (alimentation coupée en veille)
                                           │ adaptation + Pi
                                           ├─ R17 → antenne imprimée 433,92 MHz
                                           └─ R18 → fil 17,3 cm (option)
```

## Pièces clés

| Pièce | Raison |
|---|---|
| U1 ESP32-H2-WROOM-02C | Thread, et demi-trous soudables au fer sur 3 côtés |
| J1 USB-C **16 broches** | Porte D+/D-, nécessaires au flashage (absents des modèles 6 broches) |
| U3 MCP1700 | 1,6 µA au repos |
| U5 MICRF113YM6-TR | 1 GPIO, aucun réglage logiciel, +10 dBm. Même brochage : SYN115, Synoxo F115 (comparer le boîtier du F115 avant achat) |
| Q3 AO3401A | Coupe U5, qui n'a pas de veille et consomme 2 mA en continu |
| Q2 BSS138 | Commande Q1 : une GPIO à 3,3 V ne bloque pas seule un PMOS alimenté à 4,2 V |

## Approvisionnement

La liste complète (empreinte KiCad, référence fabricant, code LCSC) est dans [`fab/BOM.csv`](../fab/BOM.csv).

- **LCSC** : toutes les lignes en stock au 30 décembre 2026. Quantités faibles : U5 (67), C13 (639). Panier : importer `BOM.csv`.
- **Mouser / DigiKey** : rechercher la colonne `MPN`.
- **AliExpress** : acceptable pour connecteurs, boutons, LED. À éviter pour U1, U2, U3 et U5 (contrefaçons).

| Pièce | Point d'attention |
|---|---|
| **U1 ESP32-H2-WROOM-02C-H4S** | **À acheter avant de commander les cartes.** Fin décembre 2026 : aucun stock chez JLCPCB (C9900337017 n'accepte que des pièces fournies par le client). Pistes non vérifiées : Bürklin (réservé aux professionnels), AliExpress (contrôler la variante exacte). Ne pas prendre `-H2S` (2 Mo, trop juste pour les mises à jour sans fil) ni les anciens `-H2`/`-H4`, arrêtés |
| U5 MICRF113YM6-TR | LCSC C481380 (67 pièces au 30 décembre 2026), sinon Microchip Direct ou DigiKey. SYN115 en SOT-23-6 : aucun stock chez JLCPCB |
| Batterie | LiPo 1S 3,7 V **avec circuit de protection**, 500 mAh ou plus, JST-PH 2 mm. **Polarité à vérifier au multimètre** : elle n'est pas normalisée. Pas de LiFePO4 (le chargeur monte à 4,2 V) |
| Batterie < 400 mAh | Remplacer R3 par 10 kΩ (charge à 100 mA) |

## Budget d'énergie (estimation, non mesurée)

| Poste | Courant moyen |
|---|---|
| ESP32-H2 en light sleep | 25–85 µA |
| Réveils Thread, un par seconde | ~125 µA |
| Boucle d'ESPHome, 33 réveils par seconde | 130–330 µA |
| MCP1700 + fuites | ~2–3 µA |
| Émetteur, pont de mesure | ≈ 0 (coupés) |
| LED de statut, éteinte au repos | < 1 µA |
| **Total** | **~280–540 µA**, soit **2 à 4 mois** sur 1000 mAh, pertes de la batterie comprises ([calcul](H-lipo-ou-aaa.md)) |

La carte reste en light sleep : en deep sleep (7 µA), elle ne reçoit pas d'ordre. **Réglage de référence : un réveil Thread par seconde.** Home Assistant peut le passer à 2 s. À 3 s, des ordres valables seraient refusés : ce n'est pas proposé ([comparaison](H-lipo-ou-aaa.md#réveil-thread--1-2-ou-3-s)).

**Boucle d'ESPHome** : elle lit BOOT et l'USB toutes les 30 ms (`led.yaml`). Hypothèse : 10 mA (fiche du H2, 96 MHz) pendant 0,4 à 1 ms par réveil. C'est le poste le plus incertain, à mesurer en premier. Avec les 16 ms d'origine, il doublerait. Pour le supprimer, il faudrait réveiller la puce par les broches, ce qui reste à mettre au point sur une vraie carte.

## Charge et USB

U2 charge la batterie et alimente la carte par le même point (VBAT). Il arrête la charge quand son courant total tombe entre 11 et 18 mA (7,5 % de 196 mA). La consommation de la carte doit donc rester nettement plus basse.

| Mode | Courant de la carte | Fin de charge |
|---|---|---|
| Firmware en veille légère | ~0,3 à 0,5 mA | Oui |
| Radio en écoute continue (« Mode mise à jour ») | ~26 mA | **Non**, tant que le mode dure |
| USB relié à un ordinateur (veille légère impossible) | non mesuré | Incertaine |

- **Près d'une prise, l'USB peut rester branché sur un chargeur**, pas sur un ordinateur. À confirmer par la mesure.
- **Toujours une batterie** : sur USB seul, le démarrage n'est pas garanti.
- **Échauffement de U2** : 0,25 W à 3,7 V, soit 35 à 60 °C au-dessus de l'ambiante selon le cuivre. Il réduit seul son courant s'il chauffe trop. Ne pas charger une carte enfermée en plein soleil.
- **Pas de sortie système séparée** : elle éviterait ce partage, mais demanderait un autre chargeur et une nouvelle carte, sans utilité tant que la carte dort. À revoir si les mesures montrent que la charge ne s'arrête pas.
