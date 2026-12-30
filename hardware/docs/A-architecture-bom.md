# A – Architecture et nomenclature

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

## Choix de la puce RF

| | **MICRF113 / SYN115** | CMT2119A | CC1101 |
|---|---|---|---|
| Boîtier | SOT-23-6 | SOT-23-6 | QFN-20 (exclu) |
| Quartz | 13,56 MHz | 26 MHz | 26 MHz |
| Mise en œuvre | 1 GPIO (OOK direct) | EEPROM + outil Windows | SPI |
| Puissance | +10 dBm | +13 dBm | +10 dBm |

Le MICRF113YM6-TR est retenu : aucun réglage logiciel, une seule GPIO, et trois références au même brochage (MICRF113, SYN115, Synoxo F115). Pour le F115, comparez le dessin du boîtier avant achat.

## Approvisionnement

La liste complète (empreinte KiCad, référence fabricant, code LCSC) est dans [`fab/BOM.csv`](../fab/BOM.csv).

- **LCSC** : codes et stocks contrôlés fin décembre 2026 pour la plupart des lignes. Panier : importer `BOM.csv`.
- **Mouser / DigiKey** : rechercher la colonne `MPN`. Je n'ai pas pu ouvrir les pages Mouser, donc aucun numéro d'article Mouser n'est indiqué.
- **AliExpress** : acceptable pour connecteurs, boutons, LED. À éviter pour U1, U2, U3 et U5 (contrefaçons).

| Pièce | Point d'attention |
|---|---|
| **U1 ESP32-H2-WROOM-02C-H4S** | **Stock non vérifié : à confirmer avant de commander les cartes.** Ne pas prendre `-H2S` (2 Mo, trop juste pour Matter) |
| U5 MICRF113YM6-TR | LCSC C481380 (stock faible, 67 pièces) ou DigiKey |
| Batterie | LiPo 1S 3,7 V **avec circuit de protection**, 500 mAh ou plus, JST-PH 2 mm. **Polarité à vérifier au multimètre** : elle n'est pas normalisée. Pas de LiFePO4 (le chargeur monte à 4,2 V) |
| Batterie < 400 mAh | Remplacer R3 par 10 kΩ (charge à 100 mA) |

## Budget d'énergie (estimation, non mesurée)

| Poste | Courant moyen |
|---|---|
| ESP32-H2 en light sleep | 25–85 µA |
| Réveils Thread, un par seconde | ~125 µA |
| MCP1700 + fuites | ~2–3 µA |
| Émetteur, pont de mesure | ≈ 0 (coupés) |
| **Total** | **~150–210 µA**, soit 6 à 9 mois sur 1000 mAh |

L'objectif « quelques µA » n'est atteignable qu'en deep sleep (7 µA), où la carte **ne peut pas recevoir d'ordre** de Home Assistant. L'intervalle de réveil règle le compromis : 1 s donne ~1 s de latence, 3 s la multiplient par 1,6 à 2. Près d'une prise, laissez l'USB branché.
