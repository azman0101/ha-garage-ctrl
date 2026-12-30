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

### Installation de référence : porte 1

Moteur CAME V900E (2008), carte **ZL56**, carte radio **AF43S** sans cavalier. Source : [notice 119ET97](https://www.habitat-automatisme.com/productfiles/file/file/pdfpath/aHR0cHM6Ly9kaWZmYW0ubHVuZGltYXRpbi5iaXovLy8vZmljaGllcnMvZ2VkLzJhNjZmYTU0MGEyMGZhODVmY2JhNTMyZDUzNjJjMGNkLnBkZg.pdf), pages 12, 18 et 19.

- La ZL56 mémorise **jusqu'à 24 émetteurs à codes différents** : la passerelle s'ajoute sans remplacer les télécommandes.
- AF43S **sans cavalier = 24 bits (TAM)**, avec cavalier = 12 bits (TOP). Le firmware émet donc en 24 bits.
- La télécommande TTS44FKS a été copiée depuis l'ancienne (à confirmer) : elle émettrait alors l'ancien code TOP/TAM, pas son code d'usine.

### Apprentissage sur la ZL56

1. Maintenir **ENC/RADIO** : la LED clignote.
2. En le maintenant, faire émettre la passerelle (BOOT, 1 appui pour la porte 1).
3. LED fixe : mémorisé en commande séquentielle (ouvre-stop-ferme-stop).

**Ne jamais mettre les dip 1 et 2 sur ON en appuyant sur ENC/RADIO : cela efface toutes les télécommandes.** Le dip 1 seul modifie les butées de la porte.

Porte 2 : moteur et carte radio à identifier. Une AF43SR (code tournant) serait incompatible.

### Alternative sans radio

Un contact sec d'environ 0,5 s entre les bornes **2 et 7** équivaut à la télécommande. Les bornes 10-11 fournissent du **24 V alternatif** (continu seulement sur batterie de secours) : ne pas y brancher un module prévu pour 24 V continu.

## Côté Home Assistant

- Intégration **Matter** et un **routeur de bordure Thread** (Home Assistant Connect ZBT-1/ZBT-2, ou équivalent).
- L'ordre est une **impulsion** : la carte ne connaît pas l'état de la porte. Pour l'afficher et éviter une ouverture involontaire, ajoutez un capteur d'ouverture par porte.
- Ne déclenchez pas d'ouverture par une automatisation sans confirmation.
