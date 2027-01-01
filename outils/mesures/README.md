# Mesurer avec Claude

Le multimètre OWON XDM1041 est relié au Mac. Claude dit où poser les pointes, lit la valeur et conclut.

**État : essayé avec un appareil simulé, sous Linux.** Jamais essayé avec le vrai multimètre, ni sur un Mac.

**Jamais de mesure sur le secteur ni dans les moteurs des portes.** Seulement la carte, le montage d'essai et la batterie : moins de 6 V.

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

- Code de sortie 0 : conforme. 1 : anormal. 3 : hors gamme. 4 à 8 : pas de mesure fiable, suivre le message. 9 : rien touché, ou valeur vraiment nulle.
- **Ne jamais inventer ni arrondir une valeur manquante.**
- Le programme ne voit pas la borne du cordon rouge. La faire dire à voix haute avant chaque changement de fonction.
- Une valeur nulle ne prouve rien si une pointe ne touche pas. Faire d'abord toucher les deux pointes, ou mesurer un point connu.
- Le multimètre a l'heure et la valeur, pas l'endroit. Noter le point mesuré dans le tableau de l'essai.

**Après toute mesure de courant : remettre le cordon rouge sur la borne tension.** Sur la borne courant, le multimètre est presque un fil : poser ses pointes sur une batterie fait un court-circuit.

## 1 – Tension de l'essai 1

Pour l'[étape 3 de l'essai 1](../../docs/essais/1-montage.md#étapes).

1. Émetteur **débranché**. Câble USB retiré. Cordon rouge : borne tension. Fonction : tension continue.
2. Enfiler un fil femelle-femelle sur J1-14 (5V) et un autre sur J1-13 (G). Leurs bouts libres ne se touchent pas.
3. Brancher l'USB. Pointe rouge dans le fil du 5V, noire dans celui de G.
4. Attendu : environ 5 V.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction tension --min 4.5 --max 5.5
```

Anormal : débrancher l'USB, ne pas relier l'émetteur, suivre « [En cas d'échec](../../docs/essais/1-montage.md#en-cas-déchec) ». Une valeur négative veut dire que les pointes sont inversées.

## 2 – Polarité de la batterie

Avant [l'étape 6](../../hardware/docs/D-simulation-verification-fabrication.md#assemblage-et-première-mise-sous-tension). **Batterie débranchée de la carte.**

1. Cordon rouge : **borne tension**, à dire à voix haute. Fonction : tension continue.
2. Présenter la fiche devant J2 sans l'enfoncer. Repérer le contact qui arrivera du côté marqué « + » (broche 1).
3. Pointe rouge sur ce contact, noire sur l'autre. **Les pointes ne se touchent jamais.**
4. Attendu : entre 3,0 et 4,25 V, **positif**.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction tension --min 3.0 --max 4.25
```

- **Négatif : fiche inversée, ne pas brancher.** La carte serait détruite.
- Zéro : mauvais contact, ou protection de la batterie déclenchée. Ne pas brancher.

## 3 – Régler la limite de courant

Avant l'étape 4, **carte débranchée**. La limite passe par le multimètre, sans la carte.

1. Alimentation éteinte, réglage du courant au minimum. La rallumer, rien en sortie. Régler 3,7 V, contrôler au multimètre en tension.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction tension --min 3.6 --max 3.8
```

2. Éteindre l'alimentation. Cordon rouge : borne `µA mA`. Fonction : courant continu, gamme **500 mA**.
3. Relier la sortie de l'alimentation aux deux cordons : tout le courant traverse le multimètre. Le rallumer et monter doucement jusqu'à 50 mA.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction courant --min 0.03 --max 0.05
```

4. Éteindre. **Cordon rouge sur la borne tension.** Ne plus toucher au réglage.

Impossible de descendre sous 50 mA : ne pas brancher la carte. Avant l'essai avec U1, refaire ces étapes pour 200 mA :

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction courant --min 0.16 --max 0.2
```

## 4 – Courts-circuits à froid

Pour [l'étape 3](../../hardware/docs/D-simulation-verification-fabrication.md#assemblage-et-première-mise-sous-tension), puis de nouveau après la soudure de U1. **USB, batterie et alimentation débranchés.**

Cordon rouge : borne tension et résistance. Fonction : continuité. Toucher d'abord les pointes entre elles : bip, et moins de 1 Ω. Sinon, les cordons ou la fonction sont en cause.

| Ligne | Où poser la pointe |
|---|---|
| VBUS | C1, côté opposé à la masse |
| VBAT | J2, broche 1, marquée « + » |
| 3V3 | C4, côté opposé à la masse |
| GND | J2, broche 2 |

Trouver d'abord le côté masse de C1 et C4 : celui qui bipe avec J2, broche 2. **Si les deux côtés bipent, c'est un court-circuit.** Puis essayer les six paires :

| | VBAT | 3V3 | GND |
|---|---|---|---|
| **VBUS** | 1 | 2 | 3 |
| **VBAT** | | 4 | 5 |
| **3V3** | | | 6 |

Garder les pointes 3 s. Attendu : pas de bip continu, et 50 Ω ou plus. « Hors gamme » est aussi un bon résultat ici.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction continuite --min 50
```

Un bip bref vient d'un condensateur qui se charge. Bip continu ou moins de 50 Ω : **ne pas alimenter**, chercher le pont à la loupe.

## 5 – 3,3 V, sans U1

Pour [l'étape 4](../../hardware/docs/D-simulation-verification-fabrication.md#assemblage-et-première-mise-sous-tension). Mesures 3 et 4 réussies, **USB et batterie débranchés**.

1. Alimentation **éteinte**. Son + sur J2 broche 1, son – sur J2 broche 2. Faire relire la polarité.
2. Cordon rouge : borne tension. Fonction : tension continue. Noire sur la masse de C4, rouge de l'autre côté.
3. Allumer. Attendu : environ 3,3 V, et un courant affiché proche de 0.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction tension --min 3.2 --max 3.4
```

4. Autre valeur, limite atteinte ou pièce chaude : **éteindre aussitôt, ne pas souder U1**.
5. Mesure bonne : éteindre, débrancher l'alimentation, attendre moins de 0,1 V sur C4. Garder les deux pointes posées depuis l'étape 3 : sinon, zéro ne prouve rien. Si la tension reste, relier les deux côtés de C4 par 1 kΩ.

```
.venv/bin/python outils/mesures/mesures.py derniere --fonction tension --max 0.1
```

Après U1 : refaire la mesure 4, puis celle-ci avec la limite à 200 mA.

## Comment ça marche

`lire` interroge l'appareil quatre fois par seconde et écrit le journal. `derniere` lit ce journal : la valeur est stable si elle a bougé de moins de 0,5 % pendant 2 s. Le programme n'envoie que des questions ; il ne change ni la fonction ni la gamme.

**À confirmer à la réception** : la réponse exacte de l'appareil hors gamme, et le nom du port sur Mac. Les commandes viennent de la [liste de TheHWcave](https://github.com/TheHWcave/OWON-XDM1041), pas d'un document du fabricant.

Essais : `python3 -m unittest discover -s outils/mesures`.
