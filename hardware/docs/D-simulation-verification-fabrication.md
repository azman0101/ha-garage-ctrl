# D – Simulation, vérification et fabrication

## Simulations

```bash
cd hardware/sim
python3 check_sims.py  # les quatre modèles ngspice
python3 check_ldo.py   # rail 3,3 V aux pires cas
python3 pi_antenne.py  # antenne vue à travers le filtre en Pi
cd ../antenna && python3 validate_dipole.py && python3 sweep.py   # géométrie gravée (geometry.py)
```

| Simulation | Critère | Résultat |
|---|---|---|
| Rail 3,3 V, pic radio 123 mA | > 3,0 V | **3,264 V** |
| Rail 3,3 V, batterie à 3,4 V, radio au maximum du module (156 mA) | > 3,0 V | **3,135 V** (3,272 V à 9 dBm, réglage du firmware) |
| Rail 3,3 V, mise sous tension RF | > 3,0 V | **3,249 V** |
| Réseau RF à 868 MHz | atténuation / 434 MHz | **27 dB** (17 dB sans le Pi) |
| Réseau RF à 1,30 GHz | atténuation / 434 MHz | **76 dB** (55 dB sans le Pi) |
| Pont batterie | établi en 60 ms | 2,091 V pour 2,10 V |

Limites :
- Le modèle du MCP1700 est **comportemental**, construit d'après sa fiche technique. Espressif recommande une alimentation capable de 350 mA ; U3 en garantit 250, pour 156 mA consommés au plus. À confirmer [sur prototype](F-mesures-prototype.md).
- L'émetteur est une source de courant idéale : les chiffres sont l'atténuation **du réseau**, pas le niveau d'harmonique rayonné.
- Les parasites (ESL 0,8 nH, Q ≈ 55) sont des valeurs typiques. Le pic du réseau tombe à 534 MHz : prévoyez 1,8 / 2,2 / 2,7 pF pour régler C13.

## État de l'ERC et du DRC

| Contrôle | Erreurs | Avertissements restants |
|---|---|---|
| ERC | 0 | 1 : symbole BSS138 différent de la bibliothèque (sans effet) |
| DRC + parité schéma | 0, aucune liaison manquante | 2 : sérigraphie du connecteur USB au bord (voulu) |

Contraintes du projet : piste et isolement mini 0,15 mm, via mini 0,5 / 0,3 mm (0,6 / 0,3 utilisé), cuivre-bord 0,3 mm, trou-trou 0,25 mm. Règles RF dans `garage-gateway.kicad_dru`.

## Liste de contrôle avant commande

- [ ] ERC et DRC relancés après toute modification (touche `B` pour remplir les zones avant)
- [ ] Zones d'antenne vides de cuivre sur les deux faces
- [ ] Empreinte imprimée à l'échelle 1:1 et **pièces réelles posées dessus**, surtout U1, J1, Y1 et J2
- [ ] Module U1 en stock, polarité de la batterie vérifiée
- [ ] Gerbers relus dans GerbView ou l'aperçu JLCPCB : contour, trous, masque

## Contrôles automatiques

[`.github/workflows/controles.yml`](../../.github/workflows/controles.yml) les relance sur chaque PR et sur `main`, sans rien publier :

| Tâche | Échoue si | En local |
|---|---|---|
| Trames CAME | une durée émise ou l'ordre d'alimentation change | `python3 firmware/came-test/test/check.py` et `firmware/gateway/test/check.py` |
| Compilation | une des 4 cibles du test radio ou des 2 configurations ESPHome ne compile plus | `pio run -e esp32h2`, `esphome compile devkit-h2.yaml` |
| Simulations | une mesure manque ou sort de sa plage | `python3 hardware/sim/check_sims.py` |
| Fabrication | ERC/DRC en erreur, avertissement nouveau, ou fichier publié différent de la carte | `./hardware/scripts/archive_fab.sh && /usr/bin/python3 hardware/scripts/check_fab.py` |

Restent manuels : stock de U1, polarité de J2, empreintes imprimées à l'échelle 1:1.

## Export

`./scripts/export_fab.sh` bloque sur toute erreur ERC/DRC puis produit `fab/jlcpcb/garage-gateway-gerbers.zip`. À la main dans KiCad :

1. **Fichier → Fabrication → Gerbers** : F.Cu, B.Cu, F.Mask, B.Mask, F.Paste, F.Silkscreen, B.Silkscreen, Edge.Cuts. Cocher « Soustraire le masque de la sérigraphie », décocher X2.
2. **Générer les fichiers de perçage** : Excellon, millimètres, format décimal, trous métallisés et non métallisés séparés.
3. Zipper le tout. `F.Paste` (`.gtp`) sert au pochoir.

Le script produit deux ZIP dans `fab/jlcpcb/`, identiques sauf le calque de pâte :

| ZIP | Usage | Pâte |
|---|---|---|
| `garage-gateway-gerbers.zip` | Carte nue et pochoir, montage à la main | Toutes les pastilles CMS |
| `garage-gateway-gerbers-assemblage.zip` | **Assemblage partiel** par le fabricant | Sans U1 ni R18, qu'il ne pose pas |

Une carte déjà commandée nue n'est pas concernée. Pour un assemblage déjà commandé avec le premier ZIP, prévenir le fabricant : la pâte refondue sur U1 gênerait la pose du module.

## Commande

Valable chez JLCPCB et Seeed Fusion, avec les mêmes Gerbers (voir [Export](#export) pour choisir le ZIP).

| Option | Choix |
|---|---|
| Couches / matière / épaisseur | 2 / FR-4 / 1,6 mm |
| Quantité | 5 |
| Finition | **ENIG** si possible (pastilles plates, plus facile à la main), sinon HASL sans plomb |
| Cuivre | 1 oz |
| Piste / isolement mini | 6/6 mil (0,15 mm) |
| Perçage mini | 0,3 mm |
| Impédance contrôlée | Non |
| Demi-trous (castellated) | Non : ils sont sur le module, pas sur la carte |
| Vias borgnes ou bouchés, bords métallisés | Non |
| Vias | Recouverts (tented) |
| Pochoir | Acier inox, **face avant seule**, 0,12 mm, sans cadre |
| Assemblage | Non, ou partiel (voir plus bas) |

**Livraison en France** : l'envoi part de Chine. Choisir de préférence une livraison **DDP**, où taxes et frais sont réglés à la commande. Sinon s'ajoutent la TVA (20 %), 3 € par code douanier, 2 € par ligne de déclaration et l'avance de frais du transporteur (15 € ou plus chez DHL et FedEx).

### Option : assemblage partiel par JLCPCB

Envoyer `garage-gateway-gerbers-assemblage.zip`. `fab/jlcpcb/` contient aussi `garage-gateway-BOM-JLCPCB.csv` et `garage-gateway-CPL-JLCPCB.csv` : 49 pièces, 30 références, face avant. **U1 et J2 sont exclus** (à souder à la main) ; R18, J3 et J4 restent vides. Les rotations ont été recalées sur les empreintes de la [bibliothèque officielle JLCEDA/EasyEDA](https://easyeda.com) ([lceda.cn](https://lceda.cn/)). Vérifier quand même dans l'aperçu : point n° 1 de U2, U4, U5, sens de Q1–Q3, U3, D1, D2, et USB-C tourné vers le bord.

**Vidéos**

- [Save Money on PCB Assembly: KiCad Tips for JLC PCB](https://www.youtube.com/watch?v=OnsE6SVHsNc&t=63s) (Playduino, EN, 14 min) : le parcours de commande
- [KiCAD export to JLCPCB PCB manufacturing and SMT assembly](https://www.youtube.com/watch?v=v9FglN80EMM) (Neumi, EN, 16 min) : envoi des Gerbers, BOM et CPL ; vidéo de 2023, le site a pu changer

Ces vidéos régénèrent les fichiers avec leurs propres outils : **envoyer ceux du dépôt**, qui excluent U1 et J2 et ont des rotations déjà corrigées.

### Option : assemblage partiel par Seeed Fusion

Mêmes 49 pièces, mêmes exclusions. Fichiers à envoyer :

| Champ Seeed | Fichier |
|---|---|
| Gerbers | `fab/jlcpcb/garage-gateway-gerbers-assemblage.zip` (communs aux deux fabricants) |
| BOM | `fab/seeed/garage-gateway-BOM-Seeed.csv` ([modèle Seeed](https://support.seeed.cc/portal/en/kb/articles/how-do-i-prepare-the-bill-of-materials-bom-file-for-seeed-fusion-pcba-orders), référence fabricant) |
| CPL / Pick-and-Place | `fab/seeed/garage-gateway-CPL-Seeed.csv` (positions et rotations KiCad, en mm) |
| Plan d'assemblage | `docs/implantation.pdf` |

Ne pas échanger les CPL : celui de JLCPCB contient des rotations propres à sa bibliothèque.

## Assemblage et première mise sous tension

1. Pâte au pochoir (Sn63Pb37 ou SAC305), en masquant R18 qui reste vide. Pièces basses à l'air chaud : passifs, SOT-23, J1. Pour J1, contrôler les ponts à la loupe.
2. U1 : aligner, fixer deux coins au fer, souder les demi-trous. Pastille centrale : pâte + air chaud, ou chauffe par les 3 trous au dos.
3. Y1, SW1, SW2, puis J2 au fer. **R18, J3 et J4 restent vides.**
4. **Sans batterie** : pas de court-circuit entre VBUS, VBAT, 3V3 et GND.
5. **USB débranché**, alimentation de labo sur J2 à 3,7 V, limite 50 mA : 3,3 V sur C4. Avec l'USB, le chargeur injecterait son courant dans l'alimentation de labo.
6. Retirer l'alimentation de labo. Batterie, polarité vérifiée.
7. USB : LED de charge allumée, l'ESP32-H2 apparaît comme « USB JTAG/serial ». Sinon, maintenir BOOT, appuyer sur RESET, relâcher BOOT. 4,20 V en fin de charge.
8. [Mesures sur prototype](F-mesures-prototype.md).

### Vidéos par étape

Avec un assemblage partiel par le fabricant, il reste U1 et J2 à souder, puis les étapes 4 à 8. S'entraîner d'abord sur une carte d'essai.

| Étape | Vidéos |
|---|---|
| Avant de commencer | [Comment souder (pour l'électronique) quand on débute ?](https://www.youtube.com/watch?v=V_HkMbssIGE) (Tom's Basement, FR, 10 min)<br>[Soldering Crash Course](https://www.youtube.com/watch?v=6rmErwU5E-k) (wermy, EN, 16 min) |
| 2 – bords de U1 | [How to Solder Castellated Vias](https://www.youtube.com/watch?v=rGvvwXrv310) (SparkFun, EN, 11 min)<br>[How to solder the castellated ESP32 module on a PCB](https://www.youtube.com/watch?v=OCP7BdmnL2I) (Elektor TV, EN, 2 min) |
| 2 – pastille centrale de U1 | [Different Techniques of Soldering IC Thermal Pads](https://www.youtube.com/watch?v=ADrIWwEWF44) (Kaamos Tech, EN, 19 min) : air chaud, ou fer par le dos<br>[How to Solder QFN MLF Package by Hand](https://www.youtube.com/watch?v=X3Rc1s6EpSI) (DigiKey, EN, 13 min) : air chaud |
| 3 – J2 | [How to Solder Through-Hole Components](https://www.youtube.com/watch?v=DJH7VLGJ4fs) (DigiKey, EN, 4 min)<br>[Solder Through-hole Components](https://www.youtube.com/watch?v=vAx89WhpZ3k) (SDG Electronics, EN, 5 min) |
| 3 – retirer un pont | [Désoudage de composants électroniques #7](https://www.youtube.com/watch?v=L_zFn8HLNys) (Olivier Becker, FR, 10 min) : tresse et pompe<br>[Life Changing Tips for Wicking Solder](https://www.youtube.com/watch?v=IjOh5ShVX_w) (nanofix, EN, 21 min) |
| 4 – courts-circuits | [Comment savoir si un circuit intégré est MORT](https://www.youtube.com/watch?v=EthBylwEhdI&t=278s) (TronicsHack, FR, 13 min) : le réglage du multimètre |
| 4 et 5 – mise sous tension | [Safe Circuit Board Power-Up](https://www.youtube.com/watch?v=M1B4t4Ukrwk) (Altium Academy, EN, 10 min)<br>[Utilisation basique des alimentations de labo](https://www.youtube.com/watch?v=IluZezVE9g0) (Philippe Demerliac, FR, 11 min) |
| 6 – batterie | [Reversing the Polarity on LiPo Battery JST Connectors](https://www.youtube.com/watch?v=hyN3iTemDf4) (PTSolns, EN, 6 min) : si la fiche est inversée<br>[DIY LiPo Charge/Protect/5V Boost Circuit](https://www.youtube.com/watch?v=Fj0XuYiE7HU) (GreatScott!, EN, 12 min) : rôle du circuit de protection |

En cas de différence avec une vidéo, suivre la procédure ci-dessus.
