# E – Contrat firmware, CAME et Home Assistant

> Le firmware **n'est pas inclus**. Cette page fixe ce qu'il doit faire. Sans lui, la carte n'ouvre rien.

## Trame CAME (te = 320 µs)

| Élément | Niveau et durée |
|---|---|
| Synchronisation 12 bits | bas, 47 te = 15,04 ms |
| Synchronisation 24 bits | bas, 76 te = 24,32 ms |
| Bit de départ | haut, 1 te |
| Bit 0 | bas 1 te, haut 2 te |
| Bit 1 | bas 2 te, haut 1 te |

Bit de poids fort en premier, au moins 5 répétitions. Une trame de 24 bits dure ~48 ms.

## Deux portes indépendantes

- Mémoire non volatile : `door1` et `door2` = {code, 12 ou 24 bits, durée d'impulsion}.
- Au premier démarrage, un code aléatoire **différent** pour chaque porte.
- Matter : deux points de terminaison On/Off à retour automatique, donc **deux entités** dans Home Assistant (« Garage 1 », « Garage 2 »).
- Bouton BOOT : 1 appui = porte 1, 2 appuis = porte 2, pour l'apprentissage sans réseau.

### Apprentissage dans le récepteur (carte AF43S)

1. Maintenir **CH1** sur la carte de l'automatisme jusqu'au clignotement de la LED.
2. Appuyer sur BOOT (1 fois pour la porte 1) : la LED reste fixe, c'est mémorisé.
3. Recommencer sur l'autre automatisme avec 2 appuis.

La procédure varie selon le modèle : suivez la notice de votre automatisme.

## Côté Home Assistant

- Intégration **Matter** et un **routeur de bordure Thread** (Home Assistant Connect ZBT-1/ZBT-2, ou équivalent).
- L'ordre est une **impulsion** : la carte ne connaît pas l'état de la porte. Pour l'afficher et éviter une ouverture involontaire, ajoutez un capteur d'ouverture par porte.
- Ne déclenchez pas d'ouverture par une automatisation sans confirmation.
