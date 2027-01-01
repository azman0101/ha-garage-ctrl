# Voix off du film : script et direction d'acteur

Lu par `outils/voix.py`. Seules les lignes `>` sont envoyées à la voix. Un titre de scène correspond à une partie du film, dans le même ordre.

## Direction générale

La phrase de style, la même pour toutes les scènes, est dans `outils/voix.py`. Elle est envoyée à part et n'est jamais lue.

- **Qui parle** : quelqu'un du métier qui montre la carte à un ami débutant. Il tutoie, il ne vend rien.
- **Ton** : clair, posé, chaleureux. Le sourire s'entend, sans enthousiasme forcé.
- **Débit** : naturel. Une courte pause à chaque point, pour laisser regarder l'image.
- **À éviter** : la voix de bande-annonce, le ton de cours magistral, les mots avalés en fin de phrase.

Les intentions par scène ne sont pas envoyées : changer le style à chaque scène fait dériver la voix. Elles servent à juger une prise à l'écoute, ou à diriger une personne qui l'enregistrerait.

## Scène 1 : `titre`

**Voix off**
> Voici comment une carte électronique prend forme, du premier fichier à la commande.

**À l'écran**
- Carton de titre.

**Intention** : une invitation. Appuyer légèrement « prend forme ».

**À écouter** : rien de particulier.

## Scène 2 : `pieces`

**Voix off**
> Ceci est une reconstitution. On pose d'abord l'émetteur, puis l'antenne et son filtre. Voici le cerveau : un ESP32-H2. Viennent ensuite le régulateur, la charge de la batterie, la prise USB-C, et la mesure de batterie.

**À l'écran**
- Les pièces apparaissent dans l'ordre du texte.

**Intention** : on pose les pièces une à une sur la table. Détacher chaque élément de la liste ; « reconstitution » doit être bien net.

**À écouter** : ESP32-H2, USB-C.

## Scène 3 : `pistes`

**Voix off**
> Les pistes relient les pièces. Les vias, de petits trous, passent d'une face à l'autre. Enfin, la masse remplit les vides, sauf autour des antennes.

**À l'écran**
- Pistes, puis vias, puis cuivre de masse.

**Intention** : le dessin se remplit, le débit reste égal. Marquer « sauf ».

**À écouter** : vias (le « s » s'entend).

## Scène 4 : `historique`

**Voix off**
> Voici maintenant les vrais états du projet. La révision A place et relie tout. La révision B corrige le quartz, dessiné trop grand. Puis les textes passent en anglais, des deux côtés. Avant de commander, une relecture trouve un défaut sous le module U1 : trois trous trop serrés. Il reste 0,40 millimètre entre leurs bords, et le fabricant en demande 0,45. La révision B.1 les écarte à 0,50 millimètre. Désormais, un contrôle automatique bloque ce défaut avant la fabrication. Un K repère aussi la cathode des deux LED, et le dos porte le nom de la révision. Enfin, le montage change d'ordre : on teste l'alimentation avant de souder U1. Le circuit, les composants et l'antenne, eux, ne bougent pas.

**À l'écran**
- Les rendus KiCad des vrais états enregistrés dans git : A, B, textes anglais, puis B.1. Une vue par phrase : `ETATS` dans `outils/timelapse.py`.
- Pour la B.1, la caméra s'approche des trois trous, au dos, sur les cartes B et B.1, avec le même cadrage.

**Intention** : on passe du jeu aux faits. Un peu plus sobre ; appuyer « vrais ». La B.1 est la suite de l'histoire, pas un chapitre à part. Onze phrases, une par vue : ne pas en changer le nombre sans changer `ETATS`.

**À écouter** : quartz, 0,40 millimètre, B.1, K, LED.

## Scène 5 : `reste`

**Voix off**
> Autour de la carte, il y a aussi un programme, des contrôles automatiques et de la documentation.

**À l'écran**
- La liste des étapes se remplit.

**Intention** : une respiration, comme une parenthèse.

**À écouter** : rien de particulier.

## Scène 6 : `assemblage`

**Voix off**
> La suite est une image de synthèse, car aucune carte n'est encore fabriquée. Tu souderas deux pièces à la main : la prise de batterie, J2, puis le module U1.

**À l'écran**
- Animation d'assemblage.

**Intention** : franc sur ce qui n'existe pas encore, puis rassurant sur les deux soudures.

**À écouter** : U1, J2.

## Scène 7 : `fin`

**Voix off**
> À toi de jouer. Commence par un montage d'essai : rien n'est encore mesuré.

**À l'écran**
- Carton de fin.

**Intention** : complice sur la première phrase, sérieux sur la seconde.

**À écouter** : rien de particulier.
