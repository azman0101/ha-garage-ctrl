# Voix off du film : script et direction d'acteur

Lu par `outils/voix.py`. Seules les lignes `>` sont envoyées à la voix. Un titre de scène correspond à une partie du film, dans le même ordre. **Une phrase, une vue** : changer le nombre de phrases impose de changer la scène dans `outils/timelapse.py`, qui le vérifie.

## L'histoire en une phrase

Une batterie promettait la liberté et imposait tout le reste ; la retirer donne une carte toujours à l'écoute, à condition de prouver, avant de payer, qu'elle tiendra.

| Temps | Scène | Question laissée au spectateur |
|---|---|---|
| Promesse | `titre`, `batterie`, `historique` | Cette carte est prête. Pourquoi l'abandonner ? |
| Bascule | `bascule` | Qu'est-ce que l'USB change ? |
| Conséquences | `cerveau` | Un module plus gourmand : est-ce que ça tient ? |
| Preuves | `simulations`, `dessin`, `antenne`, `boitier`, `essais` | Et dans la réalité ? |
| Suite | `fin` | Aucune : on sait ce qu'il reste à faire. |

## Direction générale

La phrase de style, la même pour toutes les scènes, est dans `outils/voix.py`. Elle est envoyée à part et n'est jamais lue.

- **Qui parle** : quelqu'un qui a suivi le projet et le raconte à un ami débutant. Il ne vend rien, il explique ses choix.
- **Ton** : complice et posé. Une vraie curiosité dans les questions, de la simplicité dans les réponses.
- **Débit** : naturel. Une courte pause après chaque question, et à chaque point, pour laisser regarder l'image.
- **Chiffres** : détachés, jamais triomphants. Ce sont des calculs ou des simulations, et cela doit s'entendre.
- **À éviter** : la bande-annonce, le cours magistral, le regret quand une révision est abandonnée, les fins de phrase avalées.

Les intentions par scène ne sont pas envoyées : changer le style à chaque scène fait dériver la voix. Elles servent à juger une prise à l'écoute, ou à diriger une personne qui l'enregistrerait.

## Scène 1 : `titre`

**Voix off**
> Voici l'histoire d'une petite carte qui ouvre deux portes de garage, et la raison pour laquelle elle a perdu sa batterie.

**À l'écran**
- Le titre, et la Rev D.

**Intention** : poser l'énigme. Légère suspension avant « et la raison ».

**À écouter** : rien de particulier.

## Scène 2 : `batterie`

**Voix off**
> Au départ, l'idée est séduisante : une carte sur batterie, sans aucun câble. On rejoue ici sa construction. Un émetteur et son antenne commandent les deux portes. Un module ESP32-H2 reçoit les ordres par Thread, le réseau sans fil de la maison. Et tout autour, il faut de quoi alimenter, charger et surveiller la batterie. Les pistes de cuivre relient le tout.

**À l'écran**
- Reconstitution de la B.1 : les pièces dont parle chaque phrase, puis les pistes et la masse.

**Intention** : on y croit. Gourmand sur « séduisante ». « Et tout autour » glisse un premier doute.

**À écouter** : ESP32-H2, Thread.

## Scène 3 : `historique`

**Voix off**
> Dans le vrai projet, la révision A place et relie toutes les pièces. La B corrige un quartz dessiné trop grand. La C essaie quatre couches de cuivre : elle est rejetée. La B.1, enfin, écarte trois trous trop serrés sous le module. Sur le papier, cette carte est prête.

**À l'écran**
- Les rendus KiCad des vrais états enregistrés dans git, avec leur date.
- Pour la B.1, la caméra s'approche des trois trous, au dos.

**Intention** : des faits, à bon rythme. Ralentir sur « cette carte est prête » : c'est le faux sommet.

**À écouter** : quartz, révision A, la C, la B.1.

## Scène 4 : `bascule`

**Voix off**
> Alors, pourquoi l'abandonner ? Parce que la batterie décide de tout. Pour tenir deux à quatre mois, selon le calcul, la carte doit dormir, et ne se réveiller qu'une fois par seconde. Chaque ordre attend donc un réveil. Il faut aussi la recharger, et souder deux pièces à la main. La décision tombe : plus de batterie, un simple câble USB. C'est la révision D. Le prix à payer : sans courant, elle s'arrête. On l'accepte, car la télécommande d'origine reste en secours.

**À l'écran**
- La B.1, puis ses pièces liées à la batterie ; une frise des réveils ; J2 et U1.
- Le vrai schéma de la Rev D : l'entrée USB, puis la page entière.

**Intention** : le cœur du récit. Vraie question, vraie pause, puis une réponse nette. « C'est la révision D » : calme, sans roulement de tambour. Le prix à payer se dit franchement.

**À écouter** : USB, révision D.

## Scène 5 : `cerveau`

**Voix off**
> Toujours branchée, la carte n'a plus besoin de dormir. Son nouveau module, l'ESP32-C6, écoute le réseau Thread en permanence. Et le fabricant peut le poser lui-même, comme toutes les autres pièces. Ce module sait aussi faire du Wi-Fi. Le programme ne l'utilise pas, mais la carte garde cette porte ouverte. Cela impose une exigence : fournir jusqu'à 397 milliampères, contre environ 150 pour l'ancienne.

**À l'écran**
- La frise, maintenant continue ; le module sur le schéma ; les deux courants et ce que donne un petit chargeur.

**Intention** : le soulagement, puis la contrepartie. « Le programme ne l'utilise pas » doit être aussi net que « Wi-Fi ».

**À écouter** : ESP32-C6, Wi-Fi, 397 milliampères.

## Scène 6 : `simulations`

**Voix off**
> Avant de dessiner la carte, on la simule. Premier doute : avec un chargeur faible et un mauvais câble, est-ce que le 3,3 volts tient ? Il descend à 3,24 volts, et le module accepte jusqu'à 3,0. Deuxième doute : le choc du branchement. La tension bondit à 7,1 volts, mais le régulateur en supporte 18. Troisième doute : la chaleur. Dans un boîtier à 50 degrés, le régulateur atteindrait 72 degrés, loin de sa limite de 125. Attention : ce sont des calculs, pas des mesures.

**À l'écran**
- Les vraies courbes de ngspice, tracées à partir de `hardware/usb/sim/alimentation.py`, puis l'échelle des températures.

**Intention** : trois petites enquêtes. Un doute, un temps, une réponse. La dernière phrase se dit face au spectateur, sans dramatiser.

**À écouter** : 3,3 volts, 3,24 volts, 3,0, 7,1 volts.

## Scène 7 : `dessin`

**Voix off**
> Vient alors le dessin. La partie radio garde la place qu'elle avait sur la B.1 : les calculs d'antenne restent la meilleure base. Au bord droit, l'antenne Thread est à plus de cinq centimètres de l'autre antenne. La prise USB est en haut, les boutons en bas : le câble reste loin des doigts. Le régulateur, au centre, évacue sa chaleur dans le cuivre. Puis les pistes relient les pièces. Au dos, aucune ne passe sous le quartz, qui règle la fréquence de la radio.

**À l'écran**
- Les deux vrais états de la Rev D : pièces placées, puis pistes tracées. La caméra va à la zone dont parle la phrase.

**Intention** : le plaisir du travail bien rangé. Chaque choix a sa raison : appuyer la raison, pas l'endroit.

**À écouter** : B.1, cinq centimètres, quartz.

## Scène 8 : `antenne`

**Voix off**
> L'antenne des portes, on la dessine nous-mêmes, dans le cuivre de la carte. Celle de Thread et du Wi-Fi, non. Elle est déjà embarquée sur le module ESP32-C6. Mais une simulation réserve une surprise. Juste en dessous, notre carte étouffe cette antenne. Sa portée à vue serait divisée par trois. On enlève donc le morceau de carte qui se trouve dessous, et dans le calcul, la perte disparaît. L'antenne, elle, reste bien en place sur le module, au-dessus du vide. Et maintenant, à chaque modification, un contrôle automatique vérifie toutes ces règles.

**À l'écran**
- La Rev D tracée et son antenne 433 MHz. Puis le module ESP32-C6, dessiné à l'échelle sur le rendu, avec le vrai tracé de son antenne : sans lui, la découpe ressemble à une antenne retirée.
- La caméra recule, puis la vraie version découpée : carte entière, avec la largeur des deux pattes qui restent ; une coupe de profil, antenne au-dessus du vide ; puis les règles contrôlées.

**Intention** : le rebondissement. D'abord la différence entre les deux antennes, nette : « non ». Surprise sincère sur « notre carte », puis une solution toute simple. Garder « dans le calcul » bien audible, et rassurer sur « reste bien en place ».

**À écouter** : Thread, Wi-Fi, ESP32-C6.

## Scène 9 : `boitier`

**Voix off**
> Il reste à protéger la carte. L'ancien boîtier logeait la batterie dessous : il mesurait 28 millimètres d'épaisseur. Sans elle, le nouveau descend à 16,6 millimètres. La carte se pose au fond, puis le couvercle se ferme en quatre clics, sans une seule vis. Les parois gardent leurs distances avec les deux antennes, car le plastique décale leur fréquence. Un calcul vérifie que chaque pièce supporte au moins deux fois l'effort prévu. Mais ce boîtier, lui non plus, n'existe pas encore.

**À l'écran**
- L'image de synthèse du boîtier, puis les deux épaisseurs à la même échelle.
- La fermeture, animée à partir des vrais fichiers 3D ; la distance aux antennes ; les marges calculées.

**Intention** : une récompense. La batterie est partie, et l'objet devient plus simple : laisser le plaisir s'entendre sur « 16,6 millimètres ». Redevenir sobre sur la dernière phrase.

**À écouter** : 28 millimètres, 16,6 millimètres.

## Scène 10 : `essais`

**Voix off**
> Le programme, lui, est déjà essayé sur un ordinateur, avec un vrai Home Assistant. On simule 147 coupures pendant l'enregistrement des réglages : on retrouve l'ancienne version ou la nouvelle, jamais un mélange. Et un ordre vieux de plus de cinq secondes est refusé : aucune porte ne doit s'ouvrir en retard.

**À l'écran**
- Le montage de l'essai, les 147 coupures une à une, puis l'âge d'un ordre.

**Intention** : concret et rassurant. « Jamais un mélange » : posé. La sécurité des portes se dit sérieusement.

**À écouter** : Home Assistant, 147.

## Scène 11 : `fin`

**Voix off**
> Reste le plus important : la réalité. Aucune carte n'est fabriquée, et rien n'est encore mesuré. Un kit ESP32-C6 devra d'abord réussir cinq essais, jusqu'à ouvrir les deux portes. Ensuite seulement, on commandera la révision D.

**À l'écran**
- La carte, puis les cinq essais, tous à faire, puis le carton de fin.

**Intention** : sérieux, tourné vers la suite. Pas de morale : on sait quoi faire.

**À écouter** : ESP32-C6, révision D.
