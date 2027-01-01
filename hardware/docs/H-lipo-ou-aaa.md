# H – LiPo ou piles AAA rechargeables

**Réponse : garder la LiPo et la carte actuelle.** Trois AAA sont plus sûres, mais ne tiennent pas 6 mois, coûtent plus cher et obligent à ouvrir le boîtier. L'avantage ne justifie pas une nouvelle carte.

Étude par calcul, rien n'est mesuré. Prix trouvés le 1er janvier 2027 par recherche sur internet, à revérifier avant achat. Le chargeur a aussi été vu à 35,19 €.

## Autonomie

<!-- autonomie:debut (généré par hardware/sim/autonomie.py) -->
| Source | Tension pleine → vide | 3,3 V au pire | Mois, estimation actuelle | Si 2 fois plus | Si 5 fois plus |
|---|---|---|---|---|---|
| LiPo 1000 mAh (carte actuelle) | 4,2 → 3,4 V | 3,16 V | 5,2 à 7,0 | 2,8 à 3,8 | 1,2 à 1,6 |
| 2 AAA + élévateur | 2,9 → 2,2 V | 3,30 V | 2,7 à 3,7 | 1,4 à 1,9 | 0,5 à 0,8 |
| 3 AAA | 4,3 → 3,3 V | 3,05 V | 4,1 à 5,7 | 2,1 à 3,0 | 0,9 à 1,2 |
| 4 AAA | 5,8 → 4,4 V | 3,30 V | 4,1 à 5,7 | 2,1 à 3,0 | 0,9 à 1,2 |
| 4 AAA + abaisseur | 5,8 → 4,4 V | 3,30 V | 5,1 à 7,0 | 2,7 à 3,7 | 1,1 à 1,5 |
| 6 AAA (2 × 3) | 4,3 → 3,3 V | 3,07 V | 7,8 à 10,5 | 4,1 à 5,7 | 1,7 à 2,4 |
| 3 AA | 4,3 → 3,3 V | 3,05 V | 9,7 à 12,8 | 5,2 à 7,0 | 2,2 à 3,0 |
<!-- autonomie:fin -->

L'estimation actuelle est celle de la [doc A](A-architecture-bom.md#budget-dénergie-estimation-non-mesurée) : 150 à 210 µA. Les pertes de la batterie sont comprises ici.

<!-- limites:debut (généré par hardware/sim/autonomie.py) -->
Pour tenir 6 mois, la carte doit consommer au plus **180 µA** avec la LiPo de 1000 mAh, et **141 µA** avec 3 AAA. À 210 µA, il faut une LiPo d'au moins 1170 mAh.
<!-- limites:fin -->

**Combien de piles pour 6 mois ?** Six AAA, en deux groupes de trois. Ou trois AA, plus simples et plus durables, mais plus grosses. Ajouter une quatrième AAA en série n'aide pas : le régulateur perd la tension en trop.

**Aucune solution AAA ne tient si la carte consomme 5 fois plus que prévu, la LiPo non plus.** La mesure de consommation décide donc plus que le choix de la pile.

## Comparaison

| | **LiPo 1S (retenue)** | 2 AAA | 3 AAA | 4 AAA |
|---|---|---|---|---|
| Alimentation | MCP1700 actuel | Élévateur TPS61099 | MCP1700 actuel | Abaisseur à ajouter |
| Carte | Actuelle | Nouvelle | **Actuelle, sans R3** | Nouvelle |
| 6 mois | À confirmer | Non | Non | À confirmer |
| Recharge | Câble USB, sans ouvrir | Ouvrir, sortir les piles | Ouvrir, sortir les piles | Ouvrir, sortir les piles |
| Peut rester branchée | Oui, sur chargeur | Non | Non | Non |
| Risque | Feu si percée, écrasée ou surchargée. Protégée | Court-circuit : chaleur. Pas de feu de lithium | Comme 2 AAA | Comme 2 AAA |
| Épaisseur du logement | 6,5 mm, plus 1,5 mm pour le gonflement | 12 mm | 12 mm | 12 mm |

- **Tensions limites** : l'ESP32-H2 demande 3,0 V au moins, le MICRF113 1,8 V. C'est donc le H2 qui décide. Au pire moment, quand les deux radios émettent sur des piles presque vides, il reste 3,05 V avec 3 AAA : ça passe de peu.
- **4 AAA sur la carte actuelle** : juste chargées, elles montent à 5,8 V, pour un maximum de 6 V au régulateur. Trop juste.
- **Élévateur** : la version fixe à 3,3 V (TPS610994) n'existe qu'en boîtier à billes, impossible à souder au fer. La version réglable demande une self et deux résistances de plus.
- **Volume** : un support de 3 AAA mesure 52,5 × 37,5 × 12 mm. Il tient sous la carte à la place de la LiPo, avec un boîtier plus épais d'environ 4 mm.
- **Antennes** : même place que la LiPo, entre x = 45 et x = 90, donc même règle. Les piles ont une enveloppe en acier, comme la LiPo a une enveloppe en aluminium. Effet à mesurer dans les deux cas. 3 AA ou 6 AAA dépassent de cette zone ou doublent l'épaisseur.

## Coût

Hors port. Le chargeur USB et le câble sont supposés déjà là.

| | LiPo | 3 AAA |
|---|---|---|
| Batterie | [9,90 €](https://www.gotronic.fr/art-accu-lipo-3-7-vcc-1000-mah-pr523450-5813.htm) | 4 eneloop, [10,91 €](https://www.pccomponentes.fr/piles-rechargeables-panasonic-eneloop-750mah-aaa-hr03-4-unites) |
| Support | – | [1,95 €](https://www.gotronic.fr/art-coupleur-3-piles-lr3-bh2273-26959.htm) |
| Chargeur de piles | – | [28,11 €](https://bestpiles.fr/chargeur-de-piles/1373-chargeur-panasonic-eneloop-smart-plus-charger-bq-cc55-5410853063926.html) |
| Pièces retirées de la carte | – | R3 seule : environ 0 € |
| **Une carte** | **9,90 €** | **40,97 €**, ou 12,86 € si le chargeur existe déjà |
| **Cinq cartes** | **49,50 €** | **81,50 €**, ou 53,39 € (16 piles) |

- Le chargeur doit accepter les piles **une par une**. Les modèles d'entrée de gamme, comme le [BQ-CC51](https://www.pilesmoinscher.com/chargeur-de-batterie-rechargeable-ni-mh-panasonic-eneloop-bq-cc51-5410853063889-474.html) à 18,68 €, chargent par 2 ou 4 : gênant avec 3.
- Une nouvelle carte sans chargeur économiserait U2, R3, R4, D1, C1 et C2. La pièce la plus chère, U2, vaut [environ 0,45 $](https://www.lcsc.com/product-detail/C424093.html). L'élévateur coûte [1,70 $](https://www.mouser.com/ProductDetail/Texas-Instruments/TPS610994YFFR), sans sa self : aucun gain.
- L'USB reste de toute façon sur la carte, pour installer le programme et le réseau Thread.

## Essayer 3 AAA sans nouvelle carte

Possible par curiosité : le support cité a une fiche JST au pas de 2 mm, comme J2.

1. **Ne pas monter R3.** Sans elle, la [fiche du MCP73831](https://ww1.microchip.com/downloads/en/DeviceDoc/20001984g.pdf) dit que le chargeur est arrêté. **Avec R3, l'USB chargerait des piles NiMH avec un chargeur pour lithium : ne jamais le faire.**
2. Contrôler la polarité de la fiche au multimètre.
3. Abaisser les seuils du firmware : il bloque aujourd'hui les ordres sous 3,4 V. Pour 3 piles, 3,3 V. Non écrit, non testé.
4. Prévoir un boîtier plus épais. Le modèle actuel ne convient pas.
5. L'USB ne nourrit plus la carte : garder les piles en place pour la programmer.

Ne jamais mettre une LiPo sur une carte modifiée en comptant sur l'USB pour la charger.

## Recommandation

1. **Garder la LiPo protégée de 1000 mAh** sur la carte actuelle. Aucune raison de retarder la commande des cartes.
2. **Mesurer la consommation** avant de promettre 6 mois. Au-dessus de la limite indiquée plus haut, passer le réveil Thread de 1 s à 3 s ou prendre une LiPo plus grande : le boîtier accepte jusqu'à 43 × 54 mm.
3. Si la sécurité du lithium devient le premier critère, viser **3 AA** et un boîtier plus grand, pas des AAA.

## Hypothèses

- LiPo : 92 % de la capacité utilisée, 2 % de perte par mois, 3 µA pour son circuit de protection.
- NiMH : capacité minimale garantie (750 mAh), 90 % utilisés, [85 % restants après un an](https://www.panasonic.com/global/energy/products/eneloop/en/lineup.html) sans servir.
- Convertisseurs : rendement de 85 %. Pic de courant : 140 mA pour le H2 à 20 dBm et 12,5 mA pour le MICRF113, d'après leurs fiches.
- Chute du régulateur : valeur maximale de sa fiche, 0,35 V à 250 mA.
