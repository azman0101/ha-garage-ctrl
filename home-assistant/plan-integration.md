# Plan : installer la passerelle depuis Home Assistant

**Statut : plan seulement, rien n'est codé.** Le développement commence quand les [conditions de départ](#conditions-de-départ) sont réunies.

**But** : installer **et régler** la carte sans ligne de commande, sans code à copier et sans fichier à modifier. Détail des réglages : [configuration](configuration.md).

**Carte visée** : la nouvelle carte USB, avec un ESP32-C6. La carte sur batterie est en pause.

## Parcours visé

1. Charger le firmware depuis un navigateur, carte branchée à l'ordinateur.
2. Brancher la carte en USB **sur la machine qui fait tourner Home Assistant**. Il affiche « Passerelle de garage détectée ».
3. Cliquer sur « Ajouter ». Home Assistant envoie à la carte le réseau Thread qu'il connaît déjà, puis attend qu'elle soit connectée.
4. Débrancher, poser la carte à sa place. « Porte 1 » et « Porte 2 » sont prêts.
5. Apprendre chaque porte au moteur, avec BOOT.
6. Ajuster les réglages sur la page de l'appareil, si besoin.

**Pourquoi l'USB** : sans réseau Thread, la carte est injoignable par radio. Il faut un premier contact par câble. Changer de réseau plus tard demandera le même geste.

## Ce qui existe déjà

| Besoin | Déjà là |
|---|---|
| Recevoir le réseau par USB, le vérifier, le garder | Le [protocole de la carte](../firmware/gateway/components/thread_usb/protocol.h), utilisé par `reseau.py` |
| Connaître le réseau Thread | L'intégration [Thread](https://www.home-assistant.io/integrations/thread/) de Home Assistant garde le réseau préféré |
| Détecter une carte USB | La [découverte USB](https://developers.home-assistant.io/docs/creating_integration_manifest/#usb) des intégrations |
| Parler à la carte une fois connectée | L'intégration ESPHome, conservée |
| Refuser un ordre en retard | Ticket et limite dans le firmware. La limite devient réglable de 2 à 5 s, **jamais plus** |

## Étapes

Une PR par étape. Chacune est utile seule. **Les réglages sans secret ne sont pas dans cette liste** : ESPHome suffit, ils arrivent avec le firmware de la carte USB ([partage](configuration.md#qui-fait-quoi)).

| | Étape | Terminée quand |
|---|---|---|
| 1 | **Appairage** : détection USB, bouton « Ajouter », envoi du réseau, attente de la connexion, messages d'erreur clairs | Une carte neuve rejoint Thread sans ordinateur ni code copié. `reseau.py` reste pour le développement |
| 2 | **Portes** : l'intégration crée « Porte 1 » et « Porte 2 » avec le même échange de ticket | `garage.yaml` n'est plus nécessaire. Les essais de coupure donnent les mêmes refus qu'aujourd'hui |
| 3 | **Codes des portes** : page réservée aux administrateurs, code masqué par défaut | Lecture et changements refusés à un compte standard, même par l'API. Aucun code dans les états, l'historique, les journaux ni les traces ([règles](configuration.md#les-codes-des-portes)) |
| 4 | **Firmware par navigateur** : fichier prêt à l'emploi, sans secret, chargé avec [ESP Web Tools](https://esphome.github.io/esp-web-tools/) | Une carte vide est installée sans ESPHome sur l'ordinateur |
| 5 | **Mise à jour** : bouton dans Home Assistant, qui active le mode mise à jour et envoie le firmware | Une mise à jour complète par Thread réussit, et un envoi coupé laisse l'ancien firmware en marche |

## Règles à respecter

- **Le code du réseau Thread ne sort pas** : jamais affiché, ni dans le journal, ni dans le stockage de l'intégration.
- **Demander avant d'ouvrir le port USB.** Beaucoup de cartes Espressif ont le même identifiant USB. Après l'accord, vérifier que la carte répond à `!THREAD STATE` avant d'envoyer quoi que ce soit.
- **Un firmware public ne contient aucun secret**, ni clé commune à toutes les cartes.
- **La limite d'âge des ordres reste dans la carte**, et aucun ordre n'est renvoyé automatiquement.

## À vérifier avant de coder

| Question | Pourquoi |
|---|---|
| Home Assistant voit-il le port USB ? | En conteneur ou machine virtuelle, il faut lui donner accès au port |
| L'ouverture du port redémarre-t-elle la carte ? | À mesurer sur une vraie carte, pour attendre le bon moment |
| La clé de l'API peut-elle être créée à l'ajout ? | ESPHome et Home Assistant le prévoient. Nécessaire pour un firmware sans secret ; le mot de passe OTA est à traiter aussi |
| Combien de temps dure une mise à jour par Thread ? | Le mode s'arrête après 15 min par défaut |
| Comment distribuer l'intégration ? | [HACS](https://www.hacs.xyz/docs/publish/integration/) demande un dossier `custom_components/` à la racine du dépôt |

## Conditions de départ

- [ ] **Un Home Assistant accessible** pour le développement, de préférence une installation de test. Son adresse et son jeton restent hors du dépôt.
- [ ] Un accès à un port USB de cette machine.
- [ ] Un routeur de bordure Thread déjà ajouté à ce Home Assistant.
- [ ] Un kit ESP32-C6, avec l'[essai 2](../docs/essais/2-thread.md) réussi. La carte définitive n'est pas nécessaire.

## Essais

- **Sur PC** : détection, refus, câble retiré et réseau invalide avec un port simulé. Ordres et coupures avec le vrai Home Assistant de `test/e2e.py`.
- **Sur le DevKit, émetteur débranché** : carte neuve, changement de réseau, redémarrage, puis déplacement loin du routeur.
- **Avec les portes** : seulement après, en suivant l'[essai 5](../docs/essais/5-portes.md).
