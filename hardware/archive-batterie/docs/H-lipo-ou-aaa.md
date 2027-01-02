# H – Batterie : pourquoi une LiPo

> **Archive : carte B.1, sur batterie, à ne pas commander.** La carte suivie est la [Rev D](../../usb/README.md).

**Solution retenue : LiPo protégée de 1000 mAh.** Elle se recharge par USB sans ouvrir le boîtier et tiendrait 2 à 4 mois. Trois piles AAA rechargeables présentent moins de risque de feu, mais tiennent moins longtemps et se rechargent hors du boîtier.

Calcul, rien n'est mesuré.

## Autonomie

<!-- autonomie:debut (généré par hardware/archive-batterie/sim/autonomie.py) -->
| Source | Tension pleine → vide | 3,3 V au pire | Mois, estimation actuelle | Si 2 fois plus | Si 5 fois plus |
|---|---|---|---|---|---|
| LiPo 1000 mAh (carte actuelle) | 4,2 → 3,4 V | 3,16 V | 2,2 à 4,1 | 1,1 à 2,1 | 0,5 à 0,9 |
| 3 AAA | 4,3 → 3,3 V | 3,05 V | 1,7 à 3,2 | 0,8 à 1,6 | 0,3 à 0,7 |
<!-- autonomie:fin -->

L'estimation actuelle est celle de la [doc A](A-architecture-bom.md#budget-dénergie-estimation-non-mesurée) : 280 à 540 µA. Les pertes de la batterie sont comprises ici.

<!-- limites:debut (généré par hardware/archive-batterie/sim/autonomie.py) -->
Pour tenir 6 mois, la carte doit consommer au plus **180 µA** avec la LiPo de 1000 mAh, et **141 µA** avec 3 AAA. À 540 µA, il faut une LiPo d'au moins 2970 mAh.
<!-- limites:fin -->

**Mesurer la consommation avant de promettre une durée.** Pour approcher 6 mois : réduire les réveils de la boucle d'ESPHome, ou prendre une LiPo plus grande : le boîtier accepte jusqu'à 43 × 54 mm. Espacer les réveils Thread aide un peu : voir ci-dessous.

**Ne jamais brancher de piles NiMH sur la carte telle quelle :** l'USB les chargerait avec un chargeur pour lithium.

## Réveil Thread : 1, 2 ou 3 s

**1 s par défaut, 2 s au choix** dans Home Assistant (« Réactivité »). 3 s n'est pas proposé : la carte refuserait des ordres valables.

Un bouton de Home Assistant demande deux échanges : la carte donne un ticket, puis reçoit l'ordre. Un message pour la carte attend chez son routeur Thread jusqu'au réveil suivant. Le ticket part à un réveil, l'ordre arrive en général au suivant : **entre une et deux périodes en tout**, selon le moment de l'appui. La carte refuse un ordre de plus de 5 s.

| Réveil | Attente calculée, réseau parfait | Ordres refusés, même calcul | Autonomie calculée |
|---|---|---|---|
| **1 s, la référence** | 1 à 2 s | Aucun | référence |
| 2 s | 2 à 4 s | Aucun | 1,1 à 1,25 fois plus |
| 3 s | 3 à 6 s | Environ 1 sur 3 : quand l'appui tombe plus de 2 s avant le réveil | 1,2 à 1,4 fois plus |

Essai sur PC, avec un vrai Home Assistant et des réveils imités : 0 refus sur 12 à 1 s, 0 sur 24 à 2 s, 11 sur 36 à 3 s. Le réseau y est parfait : ce n'est pas une mesure. Le délai réel dépend d'[OpenThread](https://github.com/openthread/openthread/blob/main/src/core/mac/data_poll_sender.cpp) et du réseau :

- **Plus court** : si la carte émet autre chose entre-temps et que son routeur signale un message en attente, elle le demande aussitôt.
- **Plus long** : message perdu, réseau chargé. La carte compte aussi deux fois le retour du ticket, par prudence.

**Ne pas augmenter la limite de 5 s pour compenser** : elle empêche une porte de bouger en retard. L'[essai de la doc F](../../docs/F-mesures-prototype.md#réveil-thread--1-2-ou-3-s) tranchera.

## Hypothèses

- LiPo : 92 % de la capacité utilisée, 2 % de perte par mois, 3 µA pour son circuit de protection.
- NiMH : capacité minimale garantie (750 mAh), 90 % utilisés, [85 % restants après un an](https://www.panasonic.com/global/energy/products/eneloop/en/lineup.html) sans servir.
- Pic de courant : 140 mA pour le H2 à 20 dBm et 12,5 mA pour le MICRF113, d'après leurs fiches.
- Chute du régulateur : valeur maximale de sa fiche, 0,35 V à 250 mA.
