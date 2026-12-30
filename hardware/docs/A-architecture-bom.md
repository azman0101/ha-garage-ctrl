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
| MCP1700 + fuites | ~2–3 µA |
| Émetteur, pont de mesure | ≈ 0 (coupés) |
| **Total** | **~150–210 µA**, soit 6 à 9 mois sur 1000 mAh |

La carte reste en light sleep : en deep sleep (7 µA), elle ne reçoit pas d'ordre. Intervalle de réveil de 1 s : ~1 s de latence ; 3 s multiplient l'autonomie par 1,6 à 2. Près d'une prise, laisser l'USB branché.
