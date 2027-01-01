# H – Batterie : pourquoi une LiPo

**Solution retenue : LiPo protégée de 1000 mAh.** Elle se recharge par USB sans ouvrir le boîtier et vise 6 mois d'autonomie. Trois piles AAA rechargeables présentent moins de risque de feu, mais ne tiennent pas 6 mois et se rechargent hors du boîtier.

Calcul, rien n'est mesuré.

## Autonomie

<!-- autonomie:debut (généré par hardware/sim/autonomie.py) -->
| Source | Tension pleine → vide | 3,3 V au pire | Mois, estimation actuelle | Si 2 fois plus | Si 5 fois plus |
|---|---|---|---|---|---|
| LiPo 1000 mAh (carte actuelle) | 4,2 → 3,4 V | 3,16 V | 5,2 à 7,0 | 2,8 à 3,8 | 1,2 à 1,6 |
| 3 AAA | 4,3 → 3,3 V | 3,05 V | 4,1 à 5,7 | 2,1 à 3,0 | 0,9 à 1,2 |
<!-- autonomie:fin -->

L'estimation actuelle est celle de la [doc A](A-architecture-bom.md#budget-dénergie-estimation-non-mesurée) : 150 à 210 µA. Les pertes de la batterie sont comprises ici.

<!-- limites:debut (généré par hardware/sim/autonomie.py) -->
Pour tenir 6 mois, la carte doit consommer au plus **180 µA** avec la LiPo de 1000 mAh, et **141 µA** avec 3 AAA. À 210 µA, il faut une LiPo d'au moins 1170 mAh.
<!-- limites:fin -->

**Mesurer la consommation avant de promettre 6 mois.** Au-dessus de la limite, passer le réveil Thread de 1 s à 3 s ou prendre une LiPo plus grande : le boîtier accepte jusqu'à 43 × 54 mm.

**Ne jamais brancher de piles NiMH sur la carte telle quelle :** l'USB les chargerait avec un chargeur pour lithium.

## Hypothèses

- LiPo : 92 % de la capacité utilisée, 2 % de perte par mois, 3 µA pour son circuit de protection.
- NiMH : capacité minimale garantie (750 mAh), 90 % utilisés, [85 % restants après un an](https://www.panasonic.com/global/energy/products/eneloop/en/lineup.html) sans servir.
- Pic de courant : 140 mA pour le H2 à 20 dBm et 12,5 mA pour le MICRF113, d'après leurs fiches.
- Chute du régulateur : valeur maximale de sa fiche, 0,35 V à 250 mA.
