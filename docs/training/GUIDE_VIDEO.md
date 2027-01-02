# Guide vidéo

<!-- Fichier généré depuis videos.yaml : python3 scripts/verify_videos.py generate -->

Vidéos d'apprentissage, classées par phase du projet. **En cas de différence, suivre la documentation du projet.**

## À regarder avant de souder

1. [Soldering Crash Course: Basic Techniques, Tips and Advice!](https://www.youtube.com/watch?v=6rmErwU5E-k&t=169s) (wermy, EN, 16:11) : les bases
2. [SparkFun: How to Solder Castellated Vias](https://www.youtube.com/watch?v=rGvvwXrv310&t=307s) (SparkFun Electronics, EN, 10:32) : les bords de U1
3. [Different Techniques of Soldering IC Thermal Pads](https://www.youtube.com/watch?v=ADrIWwEWF44&t=65s) (Kaamos Tech, EN, 19:13) : le dessous de U1
4. [Life Changing Tips for Wicking Solder](https://www.youtube.com/watch?v=IjOh5ShVX_w&t=87s) (nanofix, EN, 21:12) : retirer un pont
5. [Safe Circuit Board Power-Up: Troubleshoot like a Pro](https://www.youtube.com/watch?v=M1B4t4Ukrwk&t=43s) (Altium Academy, EN, 9:38) : première mise sous tension

*Vidéos non visionnées. Transcription lue : 5 sur 5. Les autres passages viennent des chapitres YouTube.*

## Lire les fiches

**Aucune vidéo n'a été visionnée en entier.**

- **Contrôlé** : ce qui a servi à vérifier la vidéo. « Quelques images » : images fixes extraites par YouTube, le plus souvent trois.
- **~10 min** : durée annoncée, non confirmée. **9:47** : durée confirmée.
- **Passage non confirmé** : repère issu de la recherche initiale, à ajuster.

## Soudure et mise en route

### S1 – Bases de la soudure au fer

Couverture : **couverte**. Dans le projet : [assemblage](../../hardware/archive-batterie/docs/D-simulation-verification-fabrication.md#assemblage-et-première-mise-sous-tension).

- **[Soldering Crash Course: Basic Techniques, Tips and Advice!](https://www.youtube.com/watch?v=6rmErwU5E-k&t=169s) (wermy, EN, 16:11)**
  - Principe : chauffer les deux pièces, puis apporter la soudure ; erreurs courantes, traversant, étamage des fils, et soudure de deux cartes par des trous, proche de notre pastille centrale.
  - Limites : 300 à 325 °C avec une soudure au plomb. Pas de demi-trous.
  - Passage : [2:49–4:16](https://www.youtube.com/watch?v=6rmErwU5E-k&t=169s) erreurs courantes : joint froid, excès de soudure (transcription)
  - Passage : [6:16–9:16](https://www.youtube.com/watch?v=6rmErwU5E-k&t=376s) fils et composants traversants (chapitres automatiques de YouTube)
  - Passage : [10:38–13:04](https://www.youtube.com/watch?v=6rmErwU5E-k&t=638s) souder deux cartes par des trous (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2020-07-18.
- **[How to Solder Through-Hole Components - Another Teaching Moment \| DigiKey Electronics](https://www.youtube.com/watch?v=DJH7VLGJ4fs&t=62s) (DigiKey, EN, 3:47)**
  - Chauffer la pastille et la patte ensemble, apporter la soudure de l'autre côté, reconnaître un joint froid, retirer un excès, nettoyer.
  - Limites : Composants à longues pattes, pliées pour tenir ; J2 se maintient autrement. Ne pas insister : son boîtier est en plastique.
  - Passage : [1:02–2:56](https://www.youtube.com/watch?v=DJH7VLGJ4fs&t=62s) souder un composant et juger la soudure (chapitres automatiques de YouTube)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2020-03-31.

### S2 – Souder les bords de U1

Couverture : **couverte**. Dans le projet : [assemblage, étape 5](../../hardware/archive-batterie/docs/D-simulation-verification-fabrication.md#assemblage-et-première-mise-sous-tension).

- **[SparkFun: How to Solder Castellated Vias](https://www.youtube.com/watch?v=rGvvwXrv310&t=307s) (SparkFun Electronics, EN, 10:32)**
  - Demi-trous d'un module radio : étamer une pastille, aligner et fixer le module, souder le reste, nettoyer, puis retirer un pont à la tresse.
  - Limites : Pastille centrale non traitée. Environ 370 °C (700 °F), en sans-plomb. **Son flux soluble à l'eau est corrosif et conducteur s'il reste sur la carte** : préférer un flux sans nettoyage.
  - Passage : [5:07–7:04](https://www.youtube.com/watch?v=rGvvwXrv310&t=307s) aligner, fixer un coin et souder (transcription)
  - Passage : [7:14–7:55](https://www.youtube.com/watch?v=rGvvwXrv310&t=434s) nettoyer le flux (transcription)
  - Passage : [8:05–9:50](https://www.youtube.com/watch?v=rGvvwXrv310&t=485s) retirer un pont (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2015-05-13.
- **[Detailed soldering and inspection of Espressif ESP32-WROOM](https://www.youtube.com/watch?v=h9_0Os9QEY8) (Refik Hadzialic, EN, 12:24)**
  - Soudure au fer des bords d'un module ESP32-WROOM, sans air chaud ni four, avec flux, puis inspection des joints à la loupe.
  - Limites : Module ESP32-WROOM d'origine, plus grand que le WROOM-02C ; soudure de la pastille centrale non constatée.
  - Contrôlé : titre et chaîne, quelques images. Publiée : 2019-07-07.

À lire : [SparkFun : souder des demi-trous](https://learn.sparkfun.com/tutorials/how-to-solder-castellated-mounting-holes/all).

### S3 – Souder la pastille centrale de U1

Couverture : **couverte**. Dans le projet : [assemblage, étape 5](../../hardware/archive-batterie/docs/D-simulation-verification-fabrication.md#assemblage-et-première-mise-sous-tension).

**Attention :** les pièces voisines de U1 sont déjà soudées. Les protéger de l'air chaud et s'entraîner sur une carte d'essai.

- **[Different Techniques of Soldering IC Thermal Pads](https://www.youtube.com/watch?v=ADrIWwEWF44&t=65s) (Kaamos Tech, EN, 19:13)**
  - Pastille thermique soudée au fer par le dos : un gros trou, puis des vias, avec flux et pré-étamage. Puis air chaud à 320 °C.
  - Limites : Circuits bien plus petits que U1. L'auteur juge l'air chaud difficile à maîtriser : la pièce glisse et les composants voisins fondent ou s'envolent.
  - Passage : [1:05–2:20](https://www.youtube.com/watch?v=ADrIWwEWF44&t=65s) par un gros trou, au dos (transcription)
  - Passage : [2:26–8:35](https://www.youtube.com/watch?v=ADrIWwEWF44&t=146s) par des vias, au dos (transcription)
  - Passage : [10:45–12:50](https://www.youtube.com/watch?v=ADrIWwEWF44&t=645s) air chaud, avec ses difficultés (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2019-04-13.
- **[How to Solder QFN MLF Package by Hand (Using a Hot Air Rework Station) \| Digi-Key Electronics](https://www.youtube.com/watch?v=X3Rc1s6EpSI&t=232s) (DigiKey, EN, 13:29)**
  - Pré-étamage, flux, préchauffage vers 150 °C en 1 à 2 minutes, refusion, refroidissement lent, puis inspection et contrôle des ponts.
  - Limites : Boîtier QFN de quelques millimètres, pas un module. Station réglée à 300 °C et environ 50 % de débit. L'auteur conseille un flux sans nettoyage, car on ne peut pas nettoyer sous la pièce.
  - Passage : [3:52–6:11](https://www.youtube.com/watch?v=X3Rc1s6EpSI&t=232s) étamage des pastilles et flux (chapitres automatiques de YouTube)
  - Passage : [7:44–10:37](https://www.youtube.com/watch?v=X3Rc1s6EpSI&t=464s) pose, chauffe et refroidissement (chapitres automatiques de YouTube)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2021-08-16.

### S4 – Souder le connecteur de batterie J2

Couverture : **partielle**. Dans le projet : [assemblage, étape 2](../../hardware/archive-batterie/docs/D-simulation-verification-fabrication.md#assemblage-et-première-mise-sous-tension).

**Attention :** souder J2 sans batterie branchée.

- **[How to Solder Through-Hole Components - Another Teaching Moment \| DigiKey Electronics](https://www.youtube.com/watch?v=DJH7VLGJ4fs&t=62s) (DigiKey, EN, 3:47)**
  - Chauffer la pastille et la patte ensemble, apporter la soudure de l'autre côté, reconnaître un joint froid, retirer un excès, nettoyer.
  - Limites : Composants à longues pattes, pliées pour tenir ; J2 se maintient autrement. Ne pas insister : son boîtier est en plastique.
  - Passage : [1:02–2:56](https://www.youtube.com/watch?v=DJH7VLGJ4fs&t=62s) souder un composant et juger la soudure (chapitres automatiques de YouTube)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2020-03-31.
- **[SDG #066 Solder Through-hole Components - Soldering Techniques #02](https://www.youtube.com/watch?v=vAx89WhpZ3k&t=26s) (SDG Electronics, EN, 4:50)**
  - Traversant : geste de base, défauts, retrait de ponts, et pourquoi ne pas apporter la soudure avec la panne (le flux brûle avant).
  - Limites : Composants génériques, pas de JST-PH.
  - Passage : [0:26–1:15](https://www.youtube.com/watch?v=vAx89WhpZ3k&t=26s) geste de base et manque de soudure (transcription)
  - Passage : [2:45–3:00](https://www.youtube.com/watch?v=vAx89WhpZ3k&t=165s) retirer un pont (transcription)
  - Passage : [3:21–4:00](https://www.youtube.com/watch?v=vAx89WhpZ3k&t=201s) à ne pas faire : soudure apportée par la panne (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2019-03-22.

**Manque :** aucune vidéo trouvée sur un JST-PH coudé ; le geste traversant est le même.

À lire : [SparkFun : souder du traversant](https://learn.sparkfun.com/tutorials/how-to-solder-through-hole-soldering/all).

À chercher sur YouTube : `JST PH S2B-PH-K-S solder through hole`, `souder connecteur JST PH coudé circuit imprimé`.

### S5 – Inspecter et retirer un pont

Couverture : **couverte**. Dans le projet : [assemblage, étape 5](../../hardware/archive-batterie/docs/D-simulation-verification-fabrication.md#assemblage-et-première-mise-sous-tension).

- **[Life Changing Tips for Wicking Solder](https://www.youtube.com/watch?v=IjOh5ShVX_w&t=87s) (nanofix, EN, 21:12)**
  - Couper un petit morceau de tresse, ajouter du flux, garder la panne étamée et assez large, ne jamais tirer sur une tresse collée.
  - Limites : Jusqu'à 425 °C et plus sur des cartes à réparer : commencer plus bas. L'étain au plomb ajouté est inutile pour un simple pont. Publicité de 9:14 à 11:34.
  - Passage : [1:27–2:37](https://www.youtube.com/watch?v=IjOh5ShVX_w&t=87s) couper la tresse (transcription)
  - Passage : [11:34–14:50](https://www.youtube.com/watch?v=IjOh5ShVX_w&t=694s) flux et étamage de la panne (transcription)
  - Passage : [19:17–19:35](https://www.youtube.com/watch?v=IjOh5ShVX_w&t=1157s) tresse collée : ne pas tirer (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2025-05-31.
- **[Désoudage de composants électroniques #7](https://www.youtube.com/watch?v=L_zFn8HLNys&t=369s) (Olivier Becker, FR, 9:44)**
  - Dessoudage à la pompe puis à la tresse, panne posée à plat, en coupant la tresse déjà chargée.
  - Limites : Traversant sur carte simple face, fer à 350 °C. Les joints fins de U1 demandent une tresse étroite et du flux.
  - Passage : [6:09–8:40](https://www.youtube.com/watch?v=L_zFn8HLNys&t=369s) tresse à dessouder (transcription)
  - Contrôlé : titre et chaîne, transcription, quelques images. Publiée : 2018-10-01.

### S6 – Chercher un court-circuit

Couverture : **couverte**. Dans le projet : [assemblage, étape 3](../../hardware/archive-batterie/docs/D-simulation-verification-fabrication.md#assemblage-et-première-mise-sous-tension).

**Attention :** carte hors tension, sans batterie ni USB.

- **[Board Bring-Up Checklist: Power On a New PCB Without Frying It](https://www.youtube.com/watch?v=uUMINoNyQPQ&t=33s) (LA New Product Development Team, EN, 1:41)**
  - Inspecter, mesurer chaque ligne vers la masse, alimenter à courant limité, puis essayer un bloc à la fois et tout noter.
  - Limites : Résumé très court d'un bureau d'études, qui présente ses services à la fin ; les gestes ne sont pas détaillés.
  - Passage : [0:33–0:58](https://www.youtube.com/watch?v=uUMINoNyQPQ&t=33s) les sept étapes (chapitres de l'auteur)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2026-10-17.
- **[Comment savoir si un circuit intégré est MORT (sans datasheet !)](https://www.youtube.com/watch?v=EthBylwEhdI&t=286s) (TronicsHack, FR, 13:06)**
  - Réglage du multimètre et sens du bip : le sien sonne sous environ 23 Ω, donc un bip ne prouve pas toujours un court-circuit.
  - Limites : Teste des circuits intégrés isolés (555, 74LS00). Sur la carte, des condensateurs déchargés peuvent faire biper brièvement.
  - Passage : [4:46–6:13](https://www.youtube.com/watch?v=EthBylwEhdI&t=286s) brancher le multimètre et comprendre le bip (transcription)
  - Passage : [6:38–7:10](https://www.youtube.com/watch?v=EthBylwEhdI&t=398s) contrôle masse/alimentation (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2026-09-27.

### S7 – Première mise sous tension

Couverture : **couverte**. Dans le projet : [assemblage, étape 4](../../hardware/archive-batterie/docs/D-simulation-verification-fabrication.md#assemblage-et-première-mise-sous-tension).

**Attention :** 3,7 V et 50 mA sur J2, USB débranché.

- **[Safe Circuit Board Power-Up: Troubleshoot like a Pro](https://www.youtube.com/watch?v=M1B4t4Ukrwk&t=43s) (Altium Academy, EN, 9:38)**
  - Résistance de chaque ligne vers la masse (quelques centaines d'ohms ou moins : suspect), branchement sortie coupée, départ à 50-100 mA, puis vérification des tensions.
  - Limites : Caméra thermique facultative. Notre limite de 50 mA et l'ordre de nos étapes priment.
  - Passage : [0:43–3:28](https://www.youtube.com/watch?v=M1B4t4Ukrwk&t=43s) mesurer les résistances (chapitres automatiques de YouTube)
  - Passage : [3:28–5:58](https://www.youtube.com/watch?v=M1B4t4Ukrwk&t=208s) première alimentation (chapitres automatiques de YouTube)
  - Passage : [7:43](https://www.youtube.com/watch?v=M1B4t4Ukrwk&t=463s) vérifier les tensions (chapitres automatiques de YouTube)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2023-03-29.
- **[Cyrob : Utilisation basique des alimentations de labo](https://www.youtube.com/watch?v=IluZezVE9g0&t=183s) (Philippe Demerliac, FR, 10:46)**
  - Réglage de la tension et de la limite de courant, juste au-dessus de la consommation attendue.
  - Limites : Le court-circuit qui sert au réglage se fait **aux bornes de l'alimentation, jamais sur la carte**. L'auteur laisse souvent 1 A et reconnaît que ce n'est pas la bonne pratique ; pour nous, 50 mA.
  - Passage : [3:03–4:16](https://www.youtube.com/watch?v=IluZezVE9g0&t=183s) régler la limite (transcription)
  - Passage : [4:44–6:31](https://www.youtube.com/watch?v=IluZezVE9g0&t=284s) choisir sa valeur (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2018-03-10.

À lire : [Altium : première mise sous tension (article de la vidéo)](https://resources.altium.com/p/expert-tips-safely-powering-your-new-pcb-first-time).

### S8 – Batterie LiPo et polarité

Couverture : **couverte**. Dans le projet : [assemblage, étape 6](../../hardware/archive-batterie/docs/D-simulation-verification-fabrication.md#assemblage-et-première-mise-sous-tension).

**Attention :** mesurer la polarité au multimètre avant de brancher. Cellule avec circuit de protection.

- **[Reversing the Polarity on LiPo Battery JST Connectors](https://www.youtube.com/watch?v=hyN3iTemDf4&t=14s) (PTSolns, EN, 6:07)**
  - Les deux sens de câblage des fiches JST-PH 2 mm existent selon les vendeurs ; inverser les contacts sans abîmer le verrou.
  - Limites : Ne remplace pas la mesure au multimètre. **La vidéo sort les deux contacts avant de les remettre : isoler le premier au ruban**, sinon ils peuvent mettre la batterie en court-circuit. Une ou deux fois au maximum par fiche.
  - Passage : [0:14–1:17](https://www.youtube.com/watch?v=hyN3iTemDf4&t=14s) les deux conventions (transcription)
  - Passage : [1:17–5:45](https://www.youtube.com/watch?v=hyN3iTemDf4&t=77s) inverser les contacts (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2025-10-21.
- **[DIY LiPo Charge/Protect/5V Boost Circuit](https://www.youtube.com/watch?v=Fj0XuYiE7HU&t=166s) (GreatScott!, EN, 11:31)**
  - Rôle du chargeur (TP4056) et de la protection contre la décharge et le court-circuit (DW01).
  - Limites : **Ne pas reproduire** : charge à 580 mA, sortie 5 V, première version ratée. Notre carte a son chargeur, et la batterie doit avoir sa propre protection. Vidéo parrainée par JLCPCB.
  - Passage : [2:46–4:30](https://www.youtube.com/watch?v=Fj0XuYiE7HU&t=166s) charge et protection (chapitres automatiques de YouTube)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2017-09-10.

## Commande des cartes

### C1 – Commander l'assemblage chez JLCPCB

Couverture : **couverte**. Dans le projet : [assemblage partiel par JLCPCB](../../hardware/archive-batterie/docs/D-simulation-verification-fabrication.md#assemblage-partiel-par-jlcpcb).

**Attention :** envoyer les fichiers du dépôt, pas ceux recréés dans les vidéos.

- **[Designing a PCB in KiCad for JLCPCB Assembly](https://www.youtube.com/watch?v=0RzE770XXYA&t=1441s) (Signal Drift, EN, 31:41)**
  - Envoi des Gerbers, de la BOM et du CPL chez JLCPCB, pièces sans référence laissées non montées, puis contrôle des rotations : l'auteur les dit parfois très fausses et les corrige avec la barre d'espace.
  - Limites : Le début crée la carte et ses fichiers : inutile ici, les nôtres sont prêts. Frais et droits de douane pour les États-Unis.
  - Passage : [24:01–28:44](https://www.youtube.com/watch?v=0RzE770XXYA&t=1441s) envoi des fichiers, pièces et rotations (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2025-07-15.
- **[Avoid Fatal Production Flaws with JLCPCB and KiCad](https://www.youtube.com/watch?v=ml03PUSPxDk&t=69s) (Signal Drift, EN, 10:16)**
  - Trois pièces mal placées dans l'aperçu JLCPCB : les reconnaître à la broche 1 et les corriger. **Modifier la BOM efface les corrections faites à la main.**
  - Limites : Notre CPL JLCPCB est déjà corrigé : s'en servir pour reconnaître une erreur, sans appliquer la méthode à nos fichiers.
  - Passage : [1:09–3:41](https://www.youtube.com/watch?v=ml03PUSPxDk&t=69s) reconnaître et corriger une rotation (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2025-11-09.

À lire : [JLCPCB : BOM et placement depuis KiCad (novembre 2026)](https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad).

### C2 – Commander l'assemblage chez Seeed Fusion

Couverture : **partielle**. Dans le projet : [assemblage partiel par Seeed Fusion](../../hardware/archive-batterie/docs/D-simulation-verification-fabrication.md#option--assemblage-partiel-par-seeed-fusion).

**Attention :** utiliser le CPL Seeed, jamais celui de JLCPCB.

- **[Get a Quotation in Seconds with Seeed Fusion PCB Assembly Service](https://www.youtube.com/watch?v=Azo8prJpH_Q) (Seeed Studio, EN, 1:19)**
  - Demande de devis chez Seeed Fusion : Gerbers, paramètres de la carte, onglet d'assemblage, BOM, puis devis.
  - Limites : De 2021, par Seeed : l'interface a pu changer. 78 secondes ; ni CPL, ni rotations, ni pièces non montées.
  - Contrôlé : titre et chaîne, transcription, quelques images. Publiée : 2021-08-19.
- **[PCB Assembly Checklist: Gerbers, BOM & Pick and Place Explained (KiCad Example)](https://www.youtube.com/watch?v=V2rnSN_lwjM&t=28s) (Simon Gelo, EN, 4:45)**
  - Rôle des Gerbers, des perçages, du fichier de placement et de la BOM ; pourquoi la référence fabricant (MPN) compte, comme chez Seeed.
  - Limites : Les écrans d'envoi sont ceux de PCBWay, pas de Seeed. Ni rotations, ni pièces non montées.
  - Passage : [0:28–4:31](https://www.youtube.com/watch?v=V2rnSN_lwjM&t=28s) les fichiers et un exemple (chapitres de l'auteur)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2026-04-17.

**Manque :** aucune vidéo trouvée de moins de deux ans sur la commande chez Seeed ; celle de 2021 est gardée car elle vient de Seeed et montre son formulaire. Aucune des deux ne montre le CPL dans ce formulaire, les rotations ou les pièces non montées.

À lire : [Seeed Fusion : guide du service](https://wiki.seeedstudio.com/Service_for_Fusion_PCB/), [Seeed Fusion : préparer la BOM](https://support.seeed.cc/portal/en/kb/articles/how-do-i-prepare-the-bill-of-materials-bom-file-for-seeed-fusion-pcba-orders) (lien non vérifié).

À chercher sur YouTube : `Seeed Fusion PCBA order BOM CPL upload 2026`, `Seeed Studio Fusion PCB assembly DNP rotation`.

## Montage d'essai et Home Assistant

### E1 – ESPHome sur Thread, sans Matter

Couverture : **partielle**. Dans le projet : [installer le firmware](../../firmware/gateway/README.md#installer).

**Attention :** installer notre configuration, pas celle des vidéos. Le code TLV est un secret.

- **[Usar Thread en ESPHome con ESP32-C6 o H2](https://www.youtube.com/watch?v=6O7aJwVFwW0&t=156s) (La Choza Digital, ES, 9:47)**
  - Bloc `openthread` avec le code TLV copié depuis Home Assistant, IPv6 activé, ajout par l'intégration ESPHome et mise à jour par Thread, plus lente. Confirme que Thread n'implique pas Matter.
  - Limites : En espagnol, sous-titres de l'auteur. Selon la vidéo (août 2025), ESPHome n'avait pas de mode économe sur Thread : ce n'est plus le cas de notre configuration (`MTD`, `poll_period`).
  - Passage : [2:36–3:43](https://www.youtube.com/watch?v=6O7aJwVFwW0&t=156s) configurer OpenThread (transcription)
  - Passage : [4:39–5:20](https://www.youtube.com/watch?v=6O7aJwVFwW0&t=279s) ajouter l'appareil (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2025-08-31.
- **[How to Add a Thread Relay to Home Assistant (100% Local Control)](https://www.youtube.com/watch?v=JO584nduPug&t=22s) (Gevako, EN, 2:19)**
  - Copier le code TLV du réseau Thread dans Home Assistant, puis ajouter un relais ESPHome sur Thread.
  - Limites : Produit du commerce, configuré par l'outil web du fabricant : ne jamais y coller notre code TLV, qui va dans `reseau.py`.
  - Passage : [0:22–0:43](https://www.youtube.com/watch?v=JO584nduPug&t=22s) copier le code TLV (transcription)
  - Passage : [1:18–1:43](https://www.youtube.com/watch?v=JO584nduPug&t=78s) ajouter l'appareil (transcription)
  - Contrôlé : titre et chaîne, transcription, quelques images. Publiée : 2026-04-16.

**Manque :** la seule vidéo trouvée qui configure un H2 ou un C6 est en espagnol ; celle en anglais montre un produit du commerce.

À lire : [ESPHome : OpenThread](https://esphome.io/components/openthread/), [Appareil Thread avec ESPHome et ESP32-H2 (article)](https://botmonster.com/smart-home/esphome-thread-esp32-h2-device/).

À chercher sur YouTube : `ESPHome OpenThread ESP32-H2 without Matter tutorial`, `ESPHome Thread ESP32-C6 Home Assistant français`.

### E2 – Routeur de bordure Thread avec SMLIGHT

Couverture : **couverte**. Dans le projet : [valider Thread sans émetteur](../../hardware/docs/F-mesures-prototype.md#1-valider-thread-sans-émetteur).

**Attention :** ne pas changer le mode de la radio qui gère Zigbee. D'après SMLIGHT, le mode routeur de bordure coupe le pont Wi-Fi et le Zigbee Hub intégré ; l'autre radio continue de fonctionner.

- **[Two Protocols, One Device, Zero Add-ons](https://www.youtube.com/watch?v=2XSAcWZh4DQ&t=78s) (Using the Wrong Words On Porpoise, EN, 8:06)**
  - Installer sur un SMLIGHT le firmware qui contient le routeur de bordure, l'activer, puis ajouter l'intégration Open Thread Border Router dans Home Assistant.
  - Limites : SLZB-MR3U, de la même série que le MR4U ; fonction en version bêta dans la vidéo. S'arrêter à 3:54 : la suite concerne Matter.
  - Passage : [1:18–3:54](https://www.youtube.com/watch?v=2XSAcWZh4DQ&t=78s) installer, activer et relier à Home Assistant (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2026-03-26.
- **[SLZB-MR4U Por fin un coordinador para Home Assistant que lo hace todo](https://www.youtube.com/watch?v=voR4B7To82s&t=362s) (HectorziN \| Domótica y Home Assistant, ES, 16:08)**
  - Réglage des deux radios, puis routeur de bordure Thread **installé dans Home Assistant** et relié à l'appareil par le réseau. Le mode intégré est seulement évoqué, à 14:38.
  - Limites : En espagnol, sous-titres de l'auteur. **Ne pas suivre la migration Zigbee** (de 6:38 à 9:31) ni changer de réseau Thread préféré sans raison. La suite, dès 11:48, concerne Matter.
  - Passage : [6:02–6:38](https://www.youtube.com/watch?v=voR4B7To82s&t=362s) choisir le mode Thread (transcription)
  - Passage : [9:54–11:36](https://www.youtube.com/watch?v=voR4B7To82s&t=594s) Thread dans Home Assistant (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2026-06-13.
- **[Présentation du firmware SMLight SLZB-OS](https://www.youtube.com/watch?v=_cw5LgqeF0E&t=92s) (Haade, FR, 9:12)**
  - Menus de SLZB-OS sur un SLZB-MR4U : une radio en Thread, l'autre en Zigbee, mises à jour et découverte par Home Assistant.
  - Limites : La liaison du routeur de bordure avec Home Assistant n'est pas montrée. Appareil fourni par SMLIGHT. L'auteur a bloqué le sien avec un script.
  - Passage : [1:32–1:58](https://www.youtube.com/watch?v=_cw5LgqeF0E&t=92s) mode de chaque radio (transcription)
  - Passage : [7:39–8:24](https://www.youtube.com/watch?v=_cw5LgqeF0E&t=459s) dans Home Assistant (transcription)
  - Contrôlé : titre et chaîne, transcription, quelques images. Publiée : 2026-03-12.

À lire : [SMLIGHT : Thread Border Router](https://smlight.tech/support/manuals/books/slzb-os/page/thread-border-router), [Home Assistant : Thread](https://www.home-assistant.io/integrations/thread/).

### E3 – Câbler le FS1000A et son antenne

Couverture : **couverte**. Dans le projet : [montage d'essai](../../firmware/gateway/README.md#montage-dessai).

**Attention :** DATA sur GPIO10 du kit ESP32-C6, module 433,92 MHz.

- **[Using Inexpensive 433 MHz RF Modules with Arduino](https://www.youtube.com/watch?v=b5C9SPVlU4U&t=237s) (DroneBot Workshop, EN, 29:50)**
  - Broches du module émetteur 433 MHz, fil quart d'onde d'environ 17,3 cm et principe de la modulation par tout ou rien.
  - Limites : Arduino et bibliothèque RadioHead : garder nos broches et notre firmware. **Garder le fil droit** : l'auteur le dit aussi efficace enroulé, mais les antennes hélicoïdales courtes sont parmi les dernières du comparatif de l'étape A3.
  - Passage : [3:57–6:42](https://www.youtube.com/watch?v=b5C9SPVlU4U&t=237s) broches et antenne (transcription)
  - Passage : [6:43–8:30](https://www.youtube.com/watch?v=b5C9SPVlU4U&t=403s) modulation par tout ou rien (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2018-02-17.

À lire : [DroneBot Workshop : modules 433 MHz (article)](https://dronebotworkshop.com/433mhz-rf-modules-arduino/).

### E4 – Lire le signal au Flipper Zero

Couverture : **couverte**. Dans le projet : [observer la trame](../../hardware/docs/F-mesures-prototype.md#2-observer-la-trame-du-prototype).

**Attention :** uniquement sur son propre matériel, sans publier de code.

- **[\[FR\] Flipper zero explication complète du module SubGhz !](https://www.youtube.com/watch?v=D6_dkgZsyyA&t=319s) (Kanjian, FR, 35:47)**
  - Sub-GHz du Flipper Zero : analyseur de fréquence, seuil de réception pour ignorer les voisins, puis Read.
  - Limites : Firmware modifié et antenne externe ; notre lecture n'en a pas besoin. À 24:52, l'auteur se trompe : **TE est une durée en microsecondes**. S'arrêter à 27:15 : la suite enregistre et réémet des signaux. Ne pas publier de capture : le code est une clé.
  - Passage : [5:19–10:02](https://www.youtube.com/watch?v=D6_dkgZsyyA&t=319s) analyseur de fréquence et seuil (transcription)
  - Passage : [16:25–20:35](https://www.youtube.com/watch?v=D6_dkgZsyyA&t=985s) lire un signal connu (Read) (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2023-10-11.
- **[Flipper Zero - Sub GHz - Frequency Analyzer](https://www.youtube.com/watch?v=AMFvhXeDP38) (Low Orbit Flux, EN, ~2 min)**
  - L'analyseur de fréquence affiche les trois derniers signaux captés, sans les enregistrer.
  - Limites : Vidéo verticale, sans description. Donne la fréquence, pas le code : utiliser ensuite Read.
  - Contrôlé : titre et chaîne, transcription, quelques images. Publiée : 2025-03-23.

À lire : [Flipper Zero : lire un signal](https://docs.flipper.net/sub-ghz/read).

## Boîtier

### B1 – Concevoir le boîtier

Couverture : **couverte**. Dans le projet : [boîtier](../../hardware/archive-batterie/docs/G-boitier.md).

- **[Simple Electronic Enclosure in FreeCAD](https://www.youtube.com/watch?v=A5-FEQfUw44) (CAD CAM Lessons, EN, 13:01)**
  - Boîtier en deux parties dans FreeCAD : volume creusé, plots, puis feuillure pour emboîter le couvercle.
  - Limites : Boîtier générique. L'auteur reconnaît que ses plots sont mal placés : les dessiner **après** la feuillure. Ni ouverture USB-C ni zones sans métal : appliquer nos cotes.
  - Passage : [0:00–2:01](https://www.youtube.com/watch?v=A5-FEQfUw44) volume creusé (transcription)
  - Passage : [4:59–7:10](https://www.youtube.com/watch?v=A5-FEQfUw44&t=299s) feuillure (transcription)
  - Contrôlé : titre et chaîne, transcription, quelques images. Publiée : date inconnue.
- **[3D Model Perfect PCB Project Boxes in Minutes!](https://www.youtube.com/watch?v=7ax-VmkeHrE&t=87s) (Garage Tinkering, EN, 30:09)**
  - Exporter la carte en STEP depuis KiCad, puis dessiner le boîtier autour : jeu, plots, trous de vis et couvercle.
  - Limites : Fusion demande un compte. **Ne pas copier ses vis dans les quatre coins** : chez nous, aucune vis ni métal près des antennes. Pas d'ouverture USB-C. Projet parrainé par PCBWay.
  - Passage : [1:27–2:53](https://www.youtube.com/watch?v=7ax-VmkeHrE&t=87s) export STEP depuis KiCad (transcription)
  - Passage : [3:40–13:10](https://www.youtube.com/watch?v=7ax-VmkeHrE&t=220s) fond, parois et plots (transcription)
  - Passage : [13:05–19:30](https://www.youtube.com/watch?v=7ax-VmkeHrE&t=785s) couvercle et vis (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2024-11-09.

### B2 – Imprimer en PETG ou ASA

Couverture : **couverte**. Dans le projet : [boîtier](../../hardware/archive-batterie/docs/G-boitier.md#usage).

- **[3d Printing PETG For Beginners! Great For Functional Parts](https://www.youtube.com/watch?v=TEAD8yKPEkc&t=514s) (ModBot, EN, 16:36)**
  - PETG à 240-245 °C, plateau vers 70 °C, ventilation à 50 % ; sécher la bobine à 65 °C pendant 2 h ou plus.
  - Limites : **Colle en bâton sur PEI lisse**, sinon la pièce peut arracher le revêtement. Rien sur les jeux d'assemblage.
  - Passage : [8:34–9:39](https://www.youtube.com/watch?v=TEAD8yKPEkc&t=514s) plateau et colle (transcription)
  - Passage : [9:51–11:07](https://www.youtube.com/watch?v=TEAD8yKPEkc&t=591s) séchage (transcription)
  - Passage : [11:08](https://www.youtube.com/watch?v=TEAD8yKPEkc&t=668s) réglages du trancheur (chapitres automatiques de YouTube)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2022-01-29.
- **[Pourquoi et comment imprimer de l'ASA ?](https://www.youtube.com/watch?v=HpgkXJZ2MtI&t=602s) (Polyfab3D, FR, 26:33)**
  - Propriétés de l'ASA, préchauffage, colle, radeau et ventilation coupée pour limiter le décollement des pièces.
  - Limites : Imprimante fermée et pièce aérée : le styrène sent et a une toxicité. Sa grande pièce s'est décollée avec le plateau. Pour un boîtier en intérieur, le PETG est plus simple. Chaîne d'un vendeur de filament.
  - Passage : [10:02–11:30](https://www.youtube.com/watch?v=HpgkXJZ2MtI&t=602s) préchauffage et colle (transcription)
  - Passage : [17:30–20:30](https://www.youtube.com/watch?v=HpgkXJZ2MtI&t=1050s) radeau, ventilation et plateau (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2024-09-20.

## Mesures

### M1 – Mesurer le courant de veille

Couverture : **couverte**. Dans le projet : [première carte Rev D](../../hardware/docs/F-mesures-prototype.md#première-carte-rev-d).

- **[Nordic PPK2 First Look: Does My ESP32 Match the Spec Sheet?](https://www.youtube.com/watch?v=D_GeCXIrokI&t=281s) (Nerdy Exile, EN, 9:59)**
  - ESP32-C6 au PPK2 en mode source, USB débranché : câblage, lecture d'une courbe, veille à 13 µA, puis estimation d'autonomie.
  - Limites : Wi-Fi et ESP-NOW, pas Thread : ses valeurs ne valent pas pour notre carte. **PPK2 à la place de la batterie, jamais en plus.**
  - Passage : [4:41–5:25](https://www.youtube.com/watch?v=D_GeCXIrokI&t=281s) sécurité et câblage (transcription)
  - Passage : [6:42–7:15](https://www.youtube.com/watch?v=D_GeCXIrokI&t=402s) lire le courant de veille (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2026-10-31.
- **[#386 How to measure low Currents for ESP/Arduino?](https://www.youtube.com/watch?v=LUB8RWzzLWc&t=105s) (Andreas Spiess, EN, 17:35)**
  - Un multimètre en gamme mA fait chuter la tension : son ESP32 redémarre à chaque pic. Le PPK2 évite ce défaut, en série ou en source.
  - Limites : ESP32 d'origine en Wi-Fi. Si la carte redémarre pendant la mesure, passer en gamme A avant de l'accuser. En mode source, ne jamais laisser la batterie branchée.
  - Passage : [1:45–5:36](https://www.youtube.com/watch?v=LUB8RWzzLWc&t=105s) défauts du multimètre (transcription)
  - Passage : [8:00–10:02](https://www.youtube.com/watch?v=LUB8RWzzLWc&t=480s) PPK2 en série, puis en source (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2021-06-13.

### M2 – Oscilloscope : chute de tension et trame

Couverture : **couverte**. Dans le projet : [première carte Rev D](../../hardware/docs/F-mesures-prototype.md#première-carte-rev-d).

- **[Using Rigol Oscilloscope Trigger to detect voltage drop](https://www.youtube.com/watch?v=tSFLTRMYXEA&t=98s) (Louie Earle, EN, 3:10)**
  - Rigol : source, front descendant, seuil, puis « Single » pour attraper une seule chute de tension.
  - Limites : Seuil de 2,6 V dans la vidéo ; pour nous, 3,0 V sur C5, avec une masse de sonde courte.
  - Passage : [1:38–2:52](https://www.youtube.com/watch?v=tSFLTRMYXEA&t=98s) régler et capturer (transcription)
  - Contrôlé : titre et chaîne, transcription, quelques images. Publiée : 2025-03-13.
- **[Lesson 4: Triggering Part 1](https://www.youtube.com/watch?v=j2vch6wAddc&t=94s) (Keysight Hands-On, EN, 6:04)**
  - Pourquoi l'image défile sans déclenchement, rôle du niveau, de la source et du front.
  - Limites : Général ; pas de chute de tension ni de trame radio.
  - Passage : [1:34–3:25](https://www.youtube.com/watch?v=j2vch6wAddc&t=94s) rôle du niveau (transcription)
  - Passage : [4:01–5:11](https://www.youtube.com/watch?v=j2vch6wAddc&t=241s) source et front (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2021-11-04.

## Antenne et radio

### A1 – Étalonner le NanoVNA et mesurer le S11

Couverture : **couverte**. Dans le projet : [réglage de l'antenne](../../hardware/archive-batterie/docs/C-routage-rf-antenne.md#réglage).

- **[Calibration du NanoVNA pour une mesure S11](https://www.youtube.com/watch?v=4KMBHha5y0I&t=22s) (S. P., FR, 3:54)**
  - Plage de fréquence, étalonnage ouvert, court-circuit et charge, sauvegarde, puis contrôle des trois points sur l'abaque de Smith.
  - Limites : Étalonnage à la prise de l'appareil, de 300 à 600 MHz ; chez nous, il se fait **au bout du coax soudé**. La mesure d'antenne est dans une autre vidéo.
  - Passage : [0:22–1:58](https://www.youtube.com/watch?v=4KMBHha5y0I&t=22s) plage et étalonnage (transcription)
  - Passage : [1:58–2:51](https://www.youtube.com/watch?v=4KMBHha5y0I&t=118s) contrôler l'étalonnage (transcription)
  - Contrôlé : titre et chaîne, transcription, quelques images. Publiée : 2025-01-19.
- **[NanoVNA - Overview and antenna measurements with S11](https://www.youtube.com/watch?v=hLPNOp0RXD8&t=170s) (MegawattKS, EN, 9:47)**
  - Lire le creux de S11, resserrer la plage pour le voir correctement et estimer la perte du câble.
  - Limites : Antenne de 3 à 23 MHz. **L'auteur se passe d'étalonnage** : chez nous il est obligatoire, au bout du coax.
  - Passage : [2:50–4:27](https://www.youtube.com/watch?v=hLPNOp0RXD8&t=170s) lire la courbe (transcription)
  - Passage : [4:59–5:54](https://www.youtube.com/watch?v=hLPNOp0RXD8&t=299s) resserrer la plage (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2020-08-03.

À lire : [Tutoduino : NanoVNA (article)](https://tutoduino.fr/menu-sdr/nanovna/).

### A2 – Accorder l'antenne

Couverture : **couverte**. Dans le projet : [réglage de l'antenne](../../hardware/archive-batterie/docs/C-routage-rf-antenne.md#réglage).

**Attention :** couper le brin est irréversible : garder une carte intacte.

- **[019 Inverted-F PCB Antenna: How to tune PCB circuits using a NanoVNA](https://www.youtube.com/watch?v=rbXq0ZwjETo&t=287s) (HB9BLA Wireless, EN, 10:48)**
  - Coax soudé à la place du module, mesure puis raccourcissement d'une antenne imprimée ; montre que la main, la table et la batterie décalent la fréquence.
  - Limites : Antenne en F pour 868 MHz. Il étalonne à la prise puis compense le câble par un retard électrique ; nous étalonnons au bout du coax. On ne coupe que si la fréquence est trop basse, 1 mm à la fois.
  - Passage : [4:47–7:17](https://www.youtube.com/watch?v=rbXq0ZwjETo&t=287s) étalonnage et point de mesure (transcription)
  - Passage : [7:17–8:54](https://www.youtube.com/watch?v=rbXq0ZwjETo&t=437s) mesure et raccourcissement (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2022-03-27.
- **[PCB Antenna - How To Design, Measure And Tune](https://www.youtube.com/watch?v=x1m8G8MAeUQ&t=3961s) (Robert Feranec, EN, 1:35:32)**
  - Chez Nordic : compenser le câble, mesurer l'antenne, choisir un condensateur sur l'abaque de Smith, puis raccourcir l'antenne. Régler avec le boîtier et la batterie en place.
  - Limites : À 2,4 GHz, avec du matériel de laboratoire : ni ses valeurs ni ses coupes de 0,5 à 0,8 mm ne se transposent à 433 MHz.
  - Passage : [1:06:01–1:06:34](https://www.youtube.com/watch?v=x1m8G8MAeUQ&t=3961s) pourquoi garder boîtier et batterie (transcription)
  - Passage : [1:08:16–1:12:00](https://www.youtube.com/watch?v=x1m8G8MAeUQ&t=4096s) compenser le câble (transcription)
  - Passage : [1:16:55–1:28:30](https://www.youtube.com/watch?v=x1m8G8MAeUQ&t=4615s) condensateur puis longueur (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2023-08-31.

### A3 – Recevoir la trame et comparer les antennes avec la bladeRF x40

Couverture : **partielle**. Dans le projet : [observer la trame](../../hardware/docs/F-mesures-prototype.md#2-observer-la-trame-du-prototype).

**Attention :** réception par antenne seulement. Ne jamais relier l'émetteur à l'entrée RX.

- **[Setting up your BladeRF](https://www.youtube.com/watch?v=wGWbYtNTPkU&t=302s) (Brier & Thorn, EN, 10:25)**
  - Installation des outils par dépôt PPA sur Linux Mint et mise à jour du firmware d'une bladeRF x40 avec `bladeRF-cli`, puis débranchement.
  - Limites : De 2017 : suivre Nuand pour les commandes et le fichier actuels. Ni 433 MHz ni OOK. La série prépare ensuite une attaque de réseau mobile : s'arrêter à cette vidéo.
  - Passage : [5:02–7:20](https://www.youtube.com/watch?v=wGWbYtNTPkU&t=302s) installer les outils (transcription)
  - Passage : [8:31–10:12](https://www.youtube.com/watch?v=wGWbYtNTPkU&t=511s) mettre à jour le firmware (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2017-11-02.
- **[Universal Radio Hacker SDR Tutorial on 433 MHz radio plugs](https://www.youtube.com/watch?v=sbqMqb6FVMY&t=201s) (hubmartin, EN, 12:05)**
  - Universal Radio Hacker : trouver la fréquence, se décaler un peu du centre, enregistrer, puis mesurer la durée d'un bit et comparer les trames.
  - Limites : Récepteur RTL-SDR, pas bladeRF. **S'arrêter à 7:44** : la suite programme un émetteur qui rejoue la trame. Ne pas le faire avec une porte.
  - Passage : [3:21–5:10](https://www.youtube.com/watch?v=sbqMqb6FVMY&t=201s) fréquence et enregistrement (transcription)
  - Passage : [5:20–7:35](https://www.youtube.com/watch?v=sbqMqb6FVMY&t=320s) durée des bits et trames (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2019-01-18.
- **[low-cost 433MHz antenna shootout (eight of 'em)](https://www.youtube.com/watch?v=aodZfsLw3Ho&t=386s) (Marcel Post, EN, 11:31)**
  - Huit antennes 433 MHz comparées à pied, une seule changée à la fois, avec un atténuateur de 30 dB pour réduire la distance d'essai. Les hélicoïdales courtes sont parmi les dernières.
  - Limites : Modules Moteino, un seul essai par antenne. Le résultat du simple fil n'est pas dans la transcription. Reprendre la méthode, pas le classement.
  - Passage : [6:26–7:19](https://www.youtube.com/watch?v=aodZfsLw3Ho&t=386s) méthode et atténuateur (transcription)
  - Passage : [8:23–11:28](https://www.youtube.com/watch?v=aodZfsLw3Ho&t=503s) résultats (transcription)
  - Contrôlé : titre et chaîne, chapitres, transcription, quelques images. Publiée : 2017-10-31.

**Manque :** aucune vidéo trouvée sur la réception OOK à 433 MHz avec une bladeRF, la mesure des durées ou la comparaison d'antennes avec ce récepteur. La fiche F décrit ces mesures et leurs limites.

À lire : [Nuand : bladeRF x40](https://www.nuand.com/product/bladerf-x40/), [Analyser un signal OOK 433 MHz avec une bladeRF xA4 et rtl_433 (article)](https://gerboise.fr/blog/analyzing-433-mhz-signals-with-bladerf/).

À chercher sur YouTube : `bladeRF x40 433 MHz OOK receive GNU Radio`, `bladeRF rtl_433 SoapySDR capture 433.92 MHz`.

## Vidéos écartées

| Vidéo | Raison | Remplacée par |
|---|---|---|
| [Comment souder (pour l'électronique) quand on débute ? TUTO](https://www.youtube.com/watch?v=V_HkMbssIGE) (Tom's Basement, FR, 9:32) | Montre la soudure posée d'abord sur la panne, puis portée sur la pièce : deux autres vidéos du guide expliquent que cela brûle le flux et donne des joints froids. L'auteur précise qu'il n'est pas un professionnel. Son flux (Griffon S39) n'est pas établi comme adapté à l'électronique. | [How to Solder Through-Hole Components - Another Teaching Moment \| DigiKey Electronics](https://www.youtube.com/watch?v=DJH7VLGJ4fs&t=62s) (DigiKey, EN, 3:47) |
| [Tutorial: KiCAD export to JLCPCB PCB manufacturing and SMT assembly](https://www.youtube.com/watch?v=v9FglN80EMM) (Neumi, EN, 15:48) | De 2023 : la remplaçante montre des écrans de 2025, les pièces non montées et la rotation de U1. | [Designing a PCB in KiCad for JLCPCB Assembly](https://www.youtube.com/watch?v=0RzE770XXYA&t=1441s) (Signal Drift, EN, 31:41) |
| [Save Money on PCB Assembly: KiCad Tips for JLC PCB](https://www.youtube.com/watch?v=OnsE6SVHsNc) (Playduino, EN, ~14 min) | Contenu non confirmé : images limitées au présentateur, chapitres non lus. | [Designing a PCB in KiCad for JLCPCB Assembly](https://www.youtube.com/watch?v=0RzE770XXYA&t=1441s) (Signal Drift, EN, 31:41) |
| [Guide Ultime Matter & Thread sur Home Assistant ! Installer le SMLIGHT MR5U](https://www.youtube.com/watch?v=v0v6ea7o3A0) (Glooob Domo, FR, ~8 min) | Montre un SLZB-MR5U et une méthode plus complexe, avec un routeur de bordure extérieur à l'appareil. | [Two Protocols, One Device, Zero Add-ons](https://www.youtube.com/watch?v=2XSAcWZh4DQ&t=78s) (Using the Wrong Words On Porpoise, EN, 8:06) |
| [Episode 3 – SMLIGHT SLZB-MRW10 with Matter over Thread in Home Assistant](https://www.youtube.com/watch?v=6NqeShjuBuU) (Tinker Tut, EN, ~9 min) | SLZB-MRW10, contenu Thread non confirmé, seconde moitié sur Matter. | [Two Protocols, One Device, Zero Add-ons](https://www.youtube.com/watch?v=2XSAcWZh4DQ&t=78s) (Using the Wrong Words On Porpoise, EN, 8:06) |
| [BladeRF + Latest GQRX on Kali Linux 2016.1 - Software Defined Radio Series #18](https://www.youtube.com/watch?v=6Dtp06-uI38) (Crazy Danish Hacker, EN, durée inconnue) | De 2016, modèle de bladeRF non précisé ; la remplaçante porte sur la x40. | [Setting up your BladeRF](https://www.youtube.com/watch?v=wGWbYtNTPkU&t=302s) (Brier & Thorn, EN, 10:25) |
| [How to solder the castellated/edge-plated ESP32 module on a PCB](https://www.youtube.com/watch?v=OCP7BdmnL2I) (Elektor TV, EN, ~2 min) | Annoncée comme une soudure au fer ; les images montrent de la pâte à la seringue et un passage au four, impossible avec U1 à poser sur une carte déjà assemblée. | [Detailed soldering and inspection of Espressif ESP32-WROOM](https://www.youtube.com/watch?v=h9_0Os9QEY8) (Refik Hadzialic, EN, 12:24) |
| [FASTEST Way to Detect Shorts on Motherboards \| laptop motherboard short circuit repair 2](https://www.youtube.com/watch?v=o7OqvwqNCbo) (Electronics Repair Basics_ERB, EN, ~9 min) | Cartes mères de PC portables, trop éloignées d'une carte neuve à deux couches. | [Board Bring-Up Checklist: Power On a New PCB Without Frying It](https://www.youtube.com/watch?v=uUMINoNyQPQ&t=33s) (LA New Product Development Team, EN, 1:41) |
| [Universal Radio Hacker - A beginners guide to decoding SDR digital signals](https://www.youtube.com/watch?v=MTzFFOBYyZA) (Darwinius Maximus, EN, ~16 min) | Part d'une capture déjà enregistrée, et l'image centrale montre une sinusoïde, pas de l'OOK ; la remplaçante montre un vrai signal 433 MHz. | [Universal Radio Hacker SDR Tutorial on 433 MHz radio plugs](https://www.youtube.com/watch?v=sbqMqb6FVMY&t=201s) (hubmartin, EN, 12:05) |
| [Seeed Studio Fusion PCB Assembly (PCBA) Service](https://www.youtube.com/watch?v=D5mZ0V0KqEE) (Seeed Studio, EN, 3:34) | Présentation commerciale de 2018 : ni envoi des fichiers, ni BOM, ni placement. | — |

## Maintenance

Modifier `docs/training/videos.yaml`, puis :

```bash
pip install pyyaml==6.0.3
python3 scripts/verify_videos.py generate
python3 scripts/verify_videos.py check
python3 scripts/verify_videos.py audit            # YouTube répond-il toujours ?
python3 scripts/verify_videos.py audit --yt-dlp   # durées et chapitres, depuis chez soi
```
