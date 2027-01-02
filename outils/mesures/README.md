# Mesurer avec Claude

Le multimètre OWON XDM1041 est relié au Mac. Claude dit où poser les pointes, lit la valeur et conclut.

**État : essayé avec un appareil simulé, sous Linux.** Jamais essayé avec le vrai multimètre, ni sur un Mac.

**Jamais de mesure sur le secteur ni dans les moteurs des portes.** Seulement le montage d'essai et la carte, alimentés en USB : moins de 6 V.

## Installer

Sur le Mac, dans Terminal, depuis le dossier du dépôt :

```
python3 -m venv .venv
.venv/bin/pip install pyserial==3.5
```

Si `python3` manque, macOS propose de l'installer : accepter.

## Brancher

1. Multimètre : cordon noir sur `COM`, rouge sur la borne de **tension et résistance**. Secteur, puis marche.
2. Câble USB vers le Mac, par le hub si besoin.
3. Première fenêtre de Terminal, à laisser ouverte :

```
.venv/bin/python outils/mesures/mesures.py lire
```

La valeur, l'unité et l'heure s'affichent en continu. Ctrl-C arrête.

| Message | Que faire |
|---|---|
| Aucun multimètre trouvé | Allumer l'appareil, changer de câble. Sinon, installer le [pilote CH34x du fabricant](https://github.com/WCHSoftGroup/ch34xser_macos) |
| Ne répond pas | Menu Utility, Serial port : 115200. Éteindre, rallumer |
| Valeur figée | Appuyer sur Run/Stop : l'affichage était en pause |
| Plusieurs appareils | Ajouter `--port` avec le nom proposé |

4. Deuxième fenêtre : `claude`, **sur le Mac, dans ce même dossier**. Une session Claude dans le cloud ne voit pas l'USB du Mac. Puis écrire :

> Lis outils/mesures/README.md et guide-moi pour la mesure 1.

Les mesures restent dans `outils/mesures/journal/`, sur le Mac : git ignore ce dossier. Le numéro de série du multimètre n'y est pas écrit. Claude reçoit les valeurs qu'il lit.

**Sans multimètre** : `python3 outils/mesures/simulateur.py` en imite un.

## Consignes pour Claude

Une mesure à la fois, dans cet ordre :

1. Vérifier la précédente, puis **annoncer** : carte alimentée ou non, borne du cordon rouge, fonction, point de chaque pointe, valeur attendue.
2. **Attendre** que la personne dise « prêt ». Ne jamais enchaîner seul.
3. **Lire** avec la commande donnée. Ajouter `--attendre 60` si ses deux mains tiennent les pointes : elles ont alors 60 s pour se poser. Ne pas l'utiliser quand la bonne valeur est zéro.
4. **Conclure** en une phrase : valeur, normale ou non, suite.

**Valeur anormale : arrêter.** Faire couper l'alimentation, ne pas passer à la suite, ne pas proposer de « réessayer pour voir ». Chercher la cause d'abord.

Autres règles :

- Code de sortie 0 : conforme. 1 : anormal. 3 : hors gamme dans un ancien journal, contrôle non validé. 4 à 8 : pas de mesure fiable, suivre le message. 9 : rien touché, ou valeur vraiment nulle.
- **Ne jamais inventer ni arrondir une valeur manquante.**
- Le programme ne voit pas la borne du cordon rouge. La faire dire à voix haute avant chaque changement de fonction.
- Une valeur nulle ne prouve rien si une pointe ne touche pas. Faire d'abord toucher les deux pointes, ou mesurer un point connu.
- Le multimètre a l'heure et la valeur, pas l'endroit. Noter le point mesuré dans le tableau de l'essai.

**Après toute mesure de courant : remettre le cordon rouge sur la borne tension.** Aucun déroulé ci-dessous n'en demande, mais sur la borne courant le multimètre est presque un fil : poser ses pointes entre 5 V et la masse fait un court-circuit.

## 1 – 5 V du kit

Pour la mesure de l'[essai 1](../../docs/essais/1-montage.md#étapes), avec le kit **ESP32-C6-DevKitC-1**. Broches lues dans le [guide d'Espressif](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html), version 1.2 du kit.

1. Émetteur **débranché**. Câble USB retiré. Cordon rouge : borne tension. Fonction : tension continue.
2. Enfiler un fil femelle-femelle sur J1-14 (5V) et un autre sur J1-15 (G). Leurs bouts libres ne se touchent pas.
3. Brancher l'USB. Pointe rouge dans le fil du 5V, noire dans celui de G.
4. Attendu : environ 5 V.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction tension --min 4.5 --max 5.5
```

Anormal : débrancher l'USB, ne pas relier l'émetteur, suivre « [En cas d'échec](../../docs/essais/1-montage.md#en-cas-déchec) ». Une valeur négative veut dire que les pointes sont inversées.

## 2 – 3,3 V du kit

Même montage, pour s'exercer sur un point connu. **Débrancher l'USB avant de déplacer un fil.**

1. Passer le fil du 5V sur J1-1 (3V3). Garder l'autre sur J1-15 (G).
2. Rebrancher l'USB. Pointe rouge dans le fil du 3V3, noire dans celui de G.
3. Attendu : environ 3,3 V.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction tension --min 3.2 --max 3.4
```

Anormal : débrancher l'USB, ne pas relier l'émetteur.

## 3 – Courts-circuits de la carte USB, à froid

Dès la réception des cartes, avant tout branchement. Points pris dans le [schéma](https://github.com/azman0101/ha-garage-ctrl/pull/47). **La carte n'est pas encore routée** : revoir cette liste avec le plan définitif avant de commencer.

Cordon rouge : borne tension et résistance. Fonction : continuité. Toucher d'abord les pointes entre elles : bip, et moins de 1 Ω. Sinon, les cordons ou la fonction sont en cause.

**Câble USB débranché.** Garder les pointes 3 s sur chaque paire :

| Paire | Pointe rouge | Pointe noire |
|---|---|---|
| Prise USB et masse | F1, côté prise USB | Coque de la prise USB |
| 5 V après le fusible et masse | C1, côté 5 V | C1, côté masse |
| 3,3 V et masse | C4, côté 3,3 V | C4, côté masse |
| 5 V et 3,3 V | C1, côté 5 V | C4, côté 3,3 V |

Vérifier sur l’écran du multimètre que la valeur est stable, atteint au moins 50 Ω et concorde avec le lecteur. Il ne doit pas y avoir de bip continu.

**Si la lecture est inconnue, hors gamme ou incohérente, ne pas alimenter.** Vérifier les contacts, puis refaire la mesure en mode résistance sur une gamme adaptée. Si la valeur reste indéterminée, suspendre l’essai. La réponse USB exacte du XDM1041 en dépassement de gamme reste à confirmer sur l’appareil.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction continuite --min 50
```

Pour la contre-mesure, garder la carte débranchée, retirer les pointes avant de passer en mode résistance, puis mesurer la même paire.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction resistance --min 50
```

Un bip bref vient d'un condensateur qui se charge. Bip continu ou moins de 50 Ω : **ne pas alimenter**, chercher la cause à la loupe.

## 4 – 3,3 V de la carte USB

Mesure 3 réussie.

1. Carte seule sur le tapis. Relier : hub, mesureur AT34, adaptateur, câble USB-C. Ne pas encore brancher la carte.
2. Cordon rouge : borne tension. Fonction : tension continue.
3. Brancher la carte, **regarder d'abord l'AT34**. Le calcul donne 0,4 A au plus. Plus de 0,5 A, odeur ou pièce chaude : **débrancher aussitôt**. L'AT34 montre le courant, il ne le coupe pas ; le fusible de la carte ne coupe qu'un fort court-circuit.
4. Sur C4 : pointe noire côté masse, rouge côté 3,3 V. Attendu : environ 3,3 V.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction tension --min 3.2 --max 3.4
```

Autre valeur : débrancher, ne pas programmer la carte, ne pas essayer la suivante.

## Comment ça marche

`lire` interroge l'appareil quatre fois par seconde et écrit le journal. `derniere` lit ce journal : la valeur est stable si elle a bougé de moins de 0,5 % pendant 2 s. Le programme n'envoie que des questions ; il ne change ni la fonction ni la gamme.

**À confirmer à la réception** : la réponse exacte de l'appareil hors gamme, et le nom du port sur Mac. Les commandes viennent de la [liste de TheHWcave](https://github.com/TheHWcave/OWON-XDM1041), pas d'un document du fabricant.

Essais : `python3 -m unittest discover -s outils/mesures`.
