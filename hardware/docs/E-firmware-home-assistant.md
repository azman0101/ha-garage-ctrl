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

### Télécommande CAME TTS44FKS (806TS-0240)

433,92 MHz, code fixe, sait copier les codes TOP, TAM et TWIN. Ses récepteurs annoncés (AF43S, RE432M, 806RV) lisent les codes fixes TOP/TAM que la carte émet.

- Le **format exact de son code d'usine n'est pas publié** (un distributeur CAME parle de « nouveau code fixe », peut-être ni 12 ni 24 bits). Ne pas prévoir de le recopier sans l'avoir mesuré (RTL-SDR ou Flipper).
- Ce format n'a pas d'importance si la carte est apprise comme une **nouvelle** télécommande.

### Apprentissage dans le récepteur

La procédure dépend de la carte moteur : suivre **sa** notice. (Le maintien de CH1/CH2 jusqu'au clignotement vaut pour la carte AF43SR, à code tournant, qui n'est pas compatible.)

**Avant de mémoriser, vérifier si le récepteur accepte plusieurs codes par canal :**

| Récepteur | Méthode |
|---|---|
| Multi-utilisateur (RE432M : 50 codes, cartes récentes) | Mémoriser la carte en plus des télécommandes existantes |
| Mono-code (cartes anciennes avec AF43S simple) | Un nouvel apprentissage peut **remplacer** le code en place. Donner le même code à tous : mémoriser la carte, puis faire copier ce code par la TTS44FKS (auto-apprentissage) |

AF43S sur carte ancienne : cavalier retiré = 24 bits, en place = 12 bits.

## Côté Home Assistant

- Intégration **Matter** et un **routeur de bordure Thread** (Home Assistant Connect ZBT-1/ZBT-2, ou équivalent).
- L'ordre est une **impulsion** : la carte ne connaît pas l'état de la porte. Pour l'afficher et éviter une ouverture involontaire, ajoutez un capteur d'ouverture par porte.
- Ne déclenchez pas d'ouverture par une automatisation sans confirmation.
