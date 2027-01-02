# E – Contrat firmware, CAME et Home Assistant

> Firmware ESPHome de la carte Rev D : [`firmware/gateway/`](../../firmware/gateway/README.md). Cette page fixe ce qu'il doit faire. **Essayé sur PC, jamais sur une carte.**

## Limites

- La carte **émet seulement** : elle ne copie pas une télécommande, elle s'apprend dans le récepteur comme une nouvelle.
- **Code fixe CAME 12/24 bits uniquement** (TOP, TAM). Codes à clé ou tournants (TWIN Key-Block, ATOMO, AF43SR) non pris en charge.
- Un code fixe peut être capté et rejoué : c'est une faiblesse du système CAME.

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

- Mémoire non volatile : codes (12 ou 24 bits), portes actives et gestes BOOT, **en deux copies contrôlées**. Aucune copie valide : rien n'est émis avant une reconfiguration par USB.
- Au premier démarrage, un code aléatoire **différent** pour chaque porte.
- **Deux boutons** dans Home Assistant (« Porte 1 », « Porte 2 »), définis dans [`home-assistant/garage.yaml`](../../home-assistant/garage.yaml). Chaque appui porte un ticket à usage unique, refusé au-delà d'une limite réglable, 5 s au plus : un ordre bloqué par une coupure ne part pas plus tard.
- Bouton BOOT : 1 appui = porte 1, 2 appuis = porte 2, réglable, pour l'apprentissage sans réseau. Tenu 2 s : affiche l'état sur la LED, sans commander de porte.
- Réseau Thread reçu par USB, gardé en mémoire, jamais affiché : [parcours et LED](../../docs/utilisation/README.md).

### Installation de référence

Les deux portes ont une carte radio CAME **AF43S** ; porte 1 : V900E (2008), carte **ZL56** ([notice 119ET97](https://www.habitat-automatisme.com/productfiles/file/file/pdfpath/aHR0cHM6Ly9kaWZmYW0ubHVuZGltYXRpbi5iaXovLy8vZmljaGllcnMvZ2VkLzJhNjZmYTU0MGEyMGZhODVmY2JhNTMyZDUzNjJjMGNkLnBkZg.pdf), pages 18 et 19).

- La ZL56 mémorise **jusqu'à 24 émetteurs à codes différents** : la passerelle s'ajoute aux télécommandes.
- AF43S **sans cavalier = 24 bits (TAM)**, avec cavalier = 12 bits (TOP). Le firmware émet en 24 bits.
- Ordre d'émission : IO11 à l'état bas (alimente U5), attendre 5 ms, puis moduler IO10. Avant de couper U5, remettre IO10 à l'état bas : la fiche du MICRF113 interdit un signal ASK sans alimentation.
- Apprentissage : [essai 5](../../docs/essais/5-portes.md).

## Côté Home Assistant

- Intégration **ESPHome** et un **routeur de bordure Thread** (Home Assistant Connect ZBT-1/ZBT-2, ou équivalent).
- La passerelle doit capter Thread **là où elle est posée**, à ~15 m au plus des portes : pas forcément dans le garage.
- L'ordre est une **impulsion** : la carte ne connaît pas l'état de la porte. Pour l'afficher et éviter une ouverture involontaire, ajoutez un capteur d'ouverture par porte.
- Ne déclenchez pas d'ouverture par une automatisation sans confirmation.
