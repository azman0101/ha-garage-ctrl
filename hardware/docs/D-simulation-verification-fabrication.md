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

Entre trous de **pastilles**, la règle monte à 0,45 mm, limite publiée par [JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities) (« Pad Hole-to-Hole Spacing ») et par [Seeed](https://support.seeed.cc/portal/en/kb/articles/fusion-pcb-specification) (« Plated through-holes »), pages lues le 1er janvier 2027. Les trois trous sous U1 sont à 0,50 mm bord à bord. En dessous de 0,45 mm, l'export s'arrête. La règle ne contrôle que les trous ronds : les fentes de J1 restent à vérifier dans l'analyse DFM du fabricant.

## Liste de contrôle avant commande

- [ ] ERC et DRC relancés après toute modification (touche `B` pour remplir les zones avant)
- [ ] Zones d'antenne vides de cuivre sur les deux faces
- [ ] Empreinte imprimée à l'échelle 1:1 et **pièces réelles posées dessus**, surtout U1, J1, Y1 et J2
- [ ] Module U1 en stock, polarité de la batterie vérifiée
- [ ] Gerbers relus dans GerbView ou l'aperçu JLCPCB : contour, trous, masque, « rev B.1 » au dos
- [ ] Analyse DFM du fabricant sans alerte sur les trous de U1 et de J1, ni sur le sens de D1 et D2 (« K » = cathode, broche 1)

## Contrôles automatiques

[`.github/workflows/controles.yml`](../../.github/workflows/controles.yml) les relance sur chaque PR et sur `main`, sans rien publier :

| Tâche | Échoue si | En local |
|---|---|---|
| Trames CAME | une durée émise ou l'ordre d'alimentation change | `python3 firmware/came-test/test/check.py` et `firmware/gateway/test/check.py` |
| Guide vidéo | la source, le guide et les sections vidéo ne concordent plus, ou un lien interne est mort | `python3 -m unittest discover -s scripts/tests && python3 scripts/verify_videos.py check` |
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

Carte à fabriquer : **rev B.1**, marquée au dos.

**N'équiper et ne mettre en service qu'une seule carte** avant les [mesures du premier exemplaire](F-mesures-prototype.md#premier-exemplaire). Le minimum de commande est de 5 : garder les autres de côté et ne rien recommander d'ici là.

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

<!-- videos:jlcpcb:debut (généré, modifier docs/training/videos.yaml) -->

**Vidéos**

- [Designing a PCB in KiCad for JLCPCB Assembly](https://www.youtube.com/watch?v=0RzE770XXYA&t=1441s) (Signal Drift, EN, 31:41) : commande, pièces non montées et rotations
- [Avoid Fatal Production Flaws with JLCPCB and KiCad](https://www.youtube.com/watch?v=ml03PUSPxDk&t=69s) (Signal Drift, EN, 10:16) : reconnaître une rotation fausse
- À lire : [JLCPCB : BOM et placement depuis KiCad (novembre 2026)](https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad)

*Vidéos non visionnées. Transcription lue : 2 sur 2. Les autres passages viennent des chapitres YouTube.*

<!-- videos:jlcpcb:fin -->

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

<!-- videos:seeed:debut (généré, modifier docs/training/videos.yaml) -->

**Vidéos**

- [Get a Quotation in Seconds with Seeed Fusion PCB Assembly Service](https://www.youtube.com/watch?v=Azo8prJpH_Q) (Seeed Studio, EN, 1:19) : le formulaire d'assemblage de Seeed
- [PCB Assembly Checklist: Gerbers, BOM & Pick and Place Explained (KiCad Example)](https://www.youtube.com/watch?v=V2rnSN_lwjM&t=28s) (Simon Gelo, EN, 4:45) : le rôle de chaque fichier
- À lire : [Seeed Fusion : guide du service](https://wiki.seeedstudio.com/Service_for_Fusion_PCB/), [Seeed Fusion : préparer la BOM](https://support.seeed.cc/portal/en/kb/articles/how-do-i-prepare-the-bill-of-materials-bom-file-for-seeed-fusion-pcba-orders) (lien non vérifié)

*Vidéos non visionnées. Transcription lue : 2 sur 2. Les autres passages viennent des chapitres YouTube.*

<!-- videos:seeed:fin -->

## Assemblage et première mise sous tension

1. Pâte au pochoir (Sn63Pb37 ou SAC305), en masquant R18 qui reste vide. Pièces basses à l'air chaud : passifs, SOT-23, J1. Pour J1, contrôler les ponts à la loupe.
2. Y1, SW1, SW2, puis J2 au fer. **U1 attend l'étape 5. R18, J3 et J4 restent vides.**
3. **À froid, USB et batterie débranchés**, multimètre en continuité : aucun court-circuit entre VBUS, VBAT, 3V3 et GND, pris deux à deux. Un bip bref vient d'un condensateur qui se charge. Bip continu : ne pas alimenter, chercher le pont à la loupe et le retirer.
4. **Sans U1, USB débranché**, alimentation de labo sur J2, 3,7 V, limite 50 mA. Avec l'USB, le chargeur injecterait son courant dans l'alimentation de labo.
   - Attendu : environ 3,3 V sur C4 (3,2 à 3,4 V), courant proche de 0 une fois les condensateurs chargés.
   - Limite de courant atteinte, pièce chaude ou autre tension : couper aussitôt, **ne pas souder U1**. Vérifier la polarité sur J2, puis U3, C3 et C4.
   - Mesure bonne : couper, débrancher l'alimentation, attendre **moins de 0,1 V sur C4**. Si la tension reste, décharger C4 par une résistance de 1 kΩ, pas par un court-circuit.
5. U1 : aligner, fixer deux coins au fer, souder les demi-trous. Pastille centrale : pâte + air chaud, ou chauffe par les 3 trous au dos. Refaire ensuite l'étape 3, puis l'étape 4 avec une limite de 200 mA (156 mA consommés au plus, calculés).
6. Retirer l'alimentation de labo. Batterie, polarité vérifiée.
7. USB : LED de charge allumée, l'ESP32-H2 apparaît comme « USB JTAG/serial ». Sinon, maintenir BOOT, appuyer sur RESET, relâcher BOOT. 4,20 V en fin de charge.
8. [Mesures sur prototype](F-mesures-prototype.md).

### Vidéos par étape

Avec un assemblage partiel par le fabricant, il reste U1 et J2 à souder : suivre les étapes 2 à 8. S'entraîner d'abord sur une carte d'essai.

<!-- videos:assemblage:debut (généré, modifier docs/training/videos.yaml) -->

| Étape | Vidéos |
|---|---|
| Avant de commencer | [Soldering Crash Course: Basic Techniques, Tips and Advice!](https://www.youtube.com/watch?v=6rmErwU5E-k&t=169s) (wermy, EN, 16:11) : les bases<br>[How to Solder Through-Hole Components - Another Teaching Moment \| DigiKey Electronics](https://www.youtube.com/watch?v=DJH7VLGJ4fs&t=62s) (DigiKey, EN, 3:47) : le geste, en 4 minutes |
| 2 – J2 | [How to Solder Through-Hole Components - Another Teaching Moment \| DigiKey Electronics](https://www.youtube.com/watch?v=DJH7VLGJ4fs&t=62s) (DigiKey, EN, 3:47) : le geste, en 4 minutes<br>[SDG #066 Solder Through-hole Components - Soldering Techniques #02](https://www.youtube.com/watch?v=vAx89WhpZ3k&t=26s) (SDG Electronics, EN, 4:50) : retrait de ponts compris<br>À lire : [SparkFun : souder du traversant](https://learn.sparkfun.com/tutorials/how-to-solder-through-hole-soldering/all) |
| 3 – courts-circuits | [Board Bring-Up Checklist: Power On a New PCB Without Frying It](https://www.youtube.com/watch?v=uUMINoNyQPQ&t=33s) (LA New Product Development Team, EN, 1:41) : la liste de contrôle, en 90 secondes<br>[Comment savoir si un circuit intégré est MORT (sans datasheet !)](https://www.youtube.com/watch?v=EthBylwEhdI&t=286s) (TronicsHack, FR, 13:06) : réglage du multimètre |
| 4 – mise sous tension | [Safe Circuit Board Power-Up: Troubleshoot like a Pro](https://www.youtube.com/watch?v=M1B4t4Ukrwk&t=43s) (Altium Academy, EN, 9:38) : première mise sous tension<br>[Cyrob : Utilisation basique des alimentations de labo](https://www.youtube.com/watch?v=IluZezVE9g0&t=183s) (Philippe Demerliac, FR, 10:46) : régler la limite de courant<br>À lire : [Altium : première mise sous tension (article de la vidéo)](https://resources.altium.com/p/expert-tips-safely-powering-your-new-pcb-first-time) |
| 5 – bords de U1 | [SparkFun: How to Solder Castellated Vias](https://www.youtube.com/watch?v=rGvvwXrv310&t=307s) (SparkFun Electronics, EN, 10:32) : les bords de U1<br>[Detailed soldering and inspection of Espressif ESP32-WROOM](https://www.youtube.com/watch?v=h9_0Os9QEY8) (Refik Hadzialic, EN, 12:24) : ESP32-WROOM au fer, puis contrôle à la loupe<br>À lire : [SparkFun : souder des demi-trous](https://learn.sparkfun.com/tutorials/how-to-solder-castellated-mounting-holes/all) |
| 5 – pastille centrale de U1 | [Different Techniques of Soldering IC Thermal Pads](https://www.youtube.com/watch?v=ADrIWwEWF44&t=65s) (Kaamos Tech, EN, 19:13) : le dessous de U1<br>[How to Solder QFN MLF Package by Hand (Using a Hot Air Rework Station) \| Digi-Key Electronics](https://www.youtube.com/watch?v=X3Rc1s6EpSI&t=232s) (DigiKey, EN, 13:29) : air chaud |
| 5 – retirer un pont | [Life Changing Tips for Wicking Solder](https://www.youtube.com/watch?v=IjOh5ShVX_w&t=87s) (nanofix, EN, 21:12) : retirer un pont<br>[Désoudage de composants électroniques #7](https://www.youtube.com/watch?v=L_zFn8HLNys&t=369s) (Olivier Becker, FR, 9:44) : pompe et tresse |
| 6 – batterie | [Reversing the Polarity on LiPo Battery JST Connectors](https://www.youtube.com/watch?v=hyN3iTemDf4&t=14s) (PTSolns, EN, 6:07) : si la fiche est inversée<br>[DIY LiPo Charge/Protect/5V Boost Circuit](https://www.youtube.com/watch?v=Fj0XuYiE7HU&t=166s) (GreatScott!, EN, 11:31) : rôle des circuits de charge et de protection |

*Vidéos non visionnées. Transcription lue : 14 sur 15. Les autres passages viennent des chapitres YouTube.*

<!-- videos:assemblage:fin -->

En cas de différence avec une vidéo, suivre la procédure ci-dessus.
