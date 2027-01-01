# C – Empilage, routage, RF et antenne

Carte 100 × 50 mm, 4 couches, FR4 1,6 mm. [Empilage et points bloquants](DFA-rev-C.md). Les résultats d’antenne de la révision B restent historiques, à recalculer puis mesurer.

| Élément | Valeur |
|---|---|
| Signaux / alimentation | 0,25 mm / 0,5 mm |
| USB et CC | 0,2 mm (connecteur au pas de 0,5 mm) |
| Vias | 0,6 / 0,3 mm, aucun dans une pastille CMS |
| **Ligne 50 Ω** | objectif à confirmer, tronçons 0,35 mm sur L2 GND, dégagement 0,25 mm |
| Vias de masse | tous les 1,6 mm le long de la ligne RF, 2,5 mm en bordure, 5 mm ailleurs |
| Pastilles | empreintes « HandSolder », module allongé de 0,5 mm vers l'extérieur |

## Isolation 2,4 GHz / 433 MHz

- Les deux antennes sont aux bords opposés, à plus de 55 mm.
- Zones sans cuivre sur les **quatre** couches hors cuivre de l’antenne imprimée : x < 36,6 mm (433 MHz) et x > 93,45 mm (2,4 GHz).
- Aucune piste ne passe sur la face arrière sous la chaîne RF, du condensateur C16 à C13. Une règle DRC impose 1 mm entre ligne 50 Ω et autres signaux.
- Vis **nylon** à droite (2,4 GHz). Boîtier plastique, batterie jamais sous une antenne. Détails : [boîtier](G-boitier.md).

## Dimensions exactes de l'antenne imprimée

Origine en haut à gauche de la carte, en mm. Piste de 1 mm, face avant seulement.

| Élément | x | y |
|---|---|---|
| Bord du plan de masse | 38 | 0,5 → 49,5 |
| Patte de court-circuit | 32 → 38 | 1 → 2 |
| Patte d'alimentation | 32 → 37 | 10 → 11 |
| 7 brins verticaux (bord gauche) | 32, 27, 22, 17, 12, 7, 2 | 1 → 49 |
| Liaisons entre brins | pas de 5 mm (4 mm de vide) | alternées bas / haut |
| **Longueur développée** | | **366 mm** |

Impédance de l'**antenne seule**, sans le filtre en Pi, calculée (FDTD, εr 4,4) selon la longueur du dernier brin :

| Dernier brin | Fréquence d'accord | Z à 433,92 MHz | Perte de désadaptation |
|---|---|---|---|
| **48 mm (gravé)** | 426 MHz | 9,5 + 7 j Ω | 2,8 dB |
| 44 mm | 430 MHz | 20 + 1 j Ω | 0,9 dB |
| 40 mm | 432 MHz | 36,5 + 0,5 j Ω | 0,1 dB |

Ce que verra le VNA **côté antenne de R17**, donc filtre en Pi compris (C15, L3, C16) : calcul `sim/pi_antenne.py`, à partir des impédances ci-dessus.

| Dernier brin | Z attendue | S11 | Perte de désadaptation |
|---|---|---|---|
| **48 mm (gravé)** | 106 + 94 j Ω | −4,4 dB | 1,9 dB |
| 44 mm | 67 + 35 j Ω | −9,9 dB | 0,5 dB |
| 40 mm | 51 + 5 j Ω | −26 dB | ~0 dB |

Le brin est **volontairement gravé trop long** : le solveur trouve une fréquence 1,5 à 3 % trop basse sur un dipôle de référence, et l'on peut couper une piste mais pas l'allonger. Repères de coupe tous les 2 mm (≈ +1 MHz/mm).

### Réglage

1. Carte hors tension. Retirer R17, souder un coax court entre la pastille antenne de R17 et la masse. NanoVNA étalonné au bout du coax.
2. Repérer la fréquence du minimum de S11. Couper le brin **seulement si elle est trop basse**, 1 mm à la fois, jusqu'au minimum de S11 à 433,92 MHz, **carte dans son boîtier**.
3. Si besoin, retoucher C16, L3, C15. Objectif : S11 < −10 dB.

À prévoir en 0805 : condensateurs C0G 1,8 / 2,2 / 2,7 / 3,9 / 6,8 / 8,2 / 10 / 12 pF (C13, C15, C16) ; selfs 6,8 / 10 / 18 / 22 nH (L3). Garder une carte intacte comme témoin.

**Sans VNA**, tel quel, la perte attendue va de 0 à ~2 dB, ce que la marge de portée absorbe. Variante la plus simple et la plus robuste : **fil de cuivre droit de 17,3 cm** dans J3, R18 = 0 Ω, R17 retirée. Ce fil contourne L3, C15 et C16 : les harmoniques sont moins filtrées, à mesurer à part.

<!-- videos:antenne:debut (généré, modifier docs/training/videos.yaml) -->

**Vidéos**

- [Calibration du NanoVNA pour une mesure S11](https://www.youtube.com/watch?v=4KMBHha5y0I&t=22s) (S. P., FR, 3:54) : étalonnage, en français
- [NanoVNA - Overview and antenna measurements with S11](https://www.youtube.com/watch?v=hLPNOp0RXD8&t=170s) (MegawattKS, EN, 9:47) : lire une courbe S11
- À lire : [Tutoduino : NanoVNA (article)](https://tutoduino.fr/menu-sdr/nanovna/)
- [019 Inverted-F PCB Antenna: How to tune PCB circuits using a NanoVNA](https://www.youtube.com/watch?v=rbXq0ZwjETo&t=287s) (HB9BLA Wireless, EN, 10:48) : même démarche, sur une antenne imprimée
- [PCB Antenna - How To Design, Measure And Tune](https://www.youtube.com/watch?v=x1m8G8MAeUQ&t=3961s) (Robert Feranec, EN, 1:35:32) : coax et réseau d'accord

*Vidéos non visionnées. Transcription lue : 4 sur 4. Les autres passages viennent des chapitres YouTube.*

<!-- videos:antenne:fin -->

## Portée à 15 m (estimation)

| Terme | Valeur |
|---|---|
| Puissance | +10 dBm |
| Antenne (gain + désaccord) | −5 à −10 dB |
| Propagation à 15 m, espace libre | −48,7 dB |
| Murs, porte métallique | −20 dB |
| Reçu | −64 à −69 dBm |
| Sensibilité d'un récepteur courant | ~ −100 dBm |
| **Marge** | **~30 dB** |

Cadre européen : 433,05–434,79 MHz, 10 mW PAR, rapport cyclique < 10 %. Utilisez R16 pour réduire la puissance (100 Ω : +8,6 dBm ; 1 kΩ : −3 dBm).
