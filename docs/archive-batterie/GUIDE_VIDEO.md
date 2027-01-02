# Guide vidéo de l'ancienne carte

> **Carte sur batterie, à ne pas commander.** Carte suivie : [guide vidéo de la Rev D](../training/GUIDE_VIDEO.md).

<!-- Fichier généré depuis docs/training/videos.yaml : python3 scripts/verify_videos.py generate -->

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
  - Limites : Composants à longues pattes, pliées pour tenir. Un fil d'antenne se tient autrement ; un connecteur en plastique fond si l'on insiste.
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
