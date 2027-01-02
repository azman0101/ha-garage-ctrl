# Utiliser la passerelle

| Je veux… | Pour qui | Fréquence | Ordinateur ? |
|---|---|---|---|
| [Commander les portes](#tous-les-jours) | Toute la maison | Tous les jours | Non |
| [Installer la carte](#première-installation) | L'installateur | Une fois, ou si le réseau Thread change | Oui |
| [Mettre à jour](#mettre-à-jour) | L'installateur | Rarement | Oui, sans câble |
| [Essayer, développer](#essais-et-développement) | Le développeur | Avant la carte définitive | Oui |

**Essayé sur PC seulement** : OpenThread et ESPHome réels, radio, port USB et LED simulés. Rien n'est mesuré sur une carte.

## Tous les jours

À garder près du boîtier : [aide-mémoire d'une page](aide-memoire.pdf).

- **Commander une porte** : bouton « Porte 1 » ou « Porte 2 » dans Home Assistant. La LED reste éteinte. **En cas d'échec, c'est le message de Home Assistant qui compte** : la LED scintille seulement si l'ordre arrive trop tard, et reste éteinte si l'émission échoue.
- **Économiser la batterie** : sur la page de l'appareil « Garage », régler « Réactivité » sur « Économe (2 s) ». Les ordres partent alors un peu plus tard, en 2 à 4 s au lieu de 1 à 2 s (calcul).
- **Recharger** : brancher l'USB tous les 2 à 4 mois (estimation). D1 est allumée pendant la charge.

### Le bouton BOOT

| Geste | Effet |
|---|---|
| 1 appui court | **Porte 1** |
| 2 appuis courts | **Porte 2** |
| Tenir 2 s ou plus | Affiche l'état. **Ne commande jamais une porte** |

Appuyer franchement : un appui de moins de 0,06 s peut être ignoré. La commande part 1 s après le dernier relâchement. La LED est allumée pendant l'émission radio, environ 1 s : **elle ne dit pas si la porte a bougé**.

**En cas de doute, ne pas appuyer de nouveau tout de suite.** Pendant la seconde d'attente, un second appui commande la porte 2. Attendre au moins 3 s après le dernier relâchement, puis regarder **les deux portes** :

- **Une porte a bougé, ou le doute persiste** : ne pas réappuyer. Une nouvelle impulsion peut l'arrêter ou inverser son mouvement.
- **Aucune n'a bougé et la zone est libre** : refaire le geste, une seule fois.

Ne pas tenir BOOT en appuyant sur RESET : la carte attendrait un firmware, LED éteinte. Appuyer de nouveau sur RESET pour en sortir.

### La LED de statut (D2)

Éteinte en usage normal. Elle parle au démarrage, en cas de panne, ou quand on **tient BOOT 2 s**. D1 est à part : elle signale seulement la charge.

| Motif | Sens | Que faire |
|---|---|---|
| Allumée 2 s, puis éteinte | Connectée | Rien |
| Un éclat par seconde | Ne trouve pas le réseau Thread | Vérifier que le routeur Thread est allumé, attendre 2 min. Sinon, appeler l'installateur |
| Scintille 2 s | Ordre de Home Assistant arrivé trop tard, ou émission impossible après un appui sur BOOT | Regarder les deux portes. Réessayer une fois, seulement si aucune n'a bougé |
| Deux éclats, pause | Batterie faible (moins de 3,5 V) | Brancher l'USB |
| Allumée, brefs creux | Mode mise à jour | Rien : il s'arrête seul après 15 min |

Les motifs diffèrent par leur rythme, pas par la couleur. Si plusieurs états s'appliquent : mise à jour, puis batterie, puis réseau.

### Rien ne répond

| Situation | Que faire |
|---|---|
| Aucune lumière en tenant BOOT | Batterie vide : brancher l'USB, attendre 10 min |
| Boutons grisés dans Home Assistant | La carte et Home Assistant ne se parlent pas. Tenir BOOT 2 s et lire la LED. Si elle dit « connectée », redémarrer Home Assistant. Sinon, appeler l'installateur |
| La LED s'allume après l'appui sur BOOT, la porte ne bouge pas | Essayer la télécommande d'origine. Si elle marche, rapprocher la passerelle de la porte. Sinon, le moteur est en cause |
| Panne du routeur ou du courant | Rien : la carte se reconnecte seule |

## Première installation

À faire **une fois**, par l'installateur. Il faut un ordinateur, un câble USB-C **avec données**, et un [routeur de bordure Thread](../../firmware/gateway/README.md#installer) dans Home Assistant. Les commandes se tapent dans le dossier `firmware/gateway`.

| | Étape | Retour |
|---|---|---|
| 1 | [Installer ESPHome](../../firmware/gateway/README.md#installer), récupérer le dépôt | |
| 2 | Copier `secrets.example.yaml` en `secrets.yaml`, remplir les deux valeurs | |
| 3 | Brancher la carte, `esphome run garage-gateway.yaml --no-logs` : sans cette option, le journal garde le port USB et bloque l'étape 4 | Un éclat par seconde, pendant 2 min |
| 4 | `python3 reseau.py`, coller le code du réseau Thread, puis Entrée. **Le code ne s'affiche pas, c'est normal** | « Terminé » à l'écran, LED allumée 2 s |
| 5 | Ajouter « Garage » dans Home Assistant | L'appareil devient disponible |
| 6 | [Copier `garage.yaml`](../../firmware/gateway/README.md#installer), redémarrer Home Assistant | « Porte 1 » et « Porte 2 » apparaissent |
| 7 | [Apprendre chaque porte au moteur](../../firmware/gateway/README.md#apprendre-aux-moteurs) avec BOOT | LED allumée pendant l'émission |

Le code de l'étape 4 se trouve dans Home Assistant : Paramètres > Appareils et services > Thread > réseau préféré > informations. C'est la clé du réseau : ne pas la publier.

**Pas encore simple** : les étapes 1 à 4 demandent une ligne de commande. L'objectif est de s'en passer, avec une intégration Home Assistant qui donnerait elle-même le réseau à la carte. Elle n'existe pas encore.

### Changer de réseau Thread, ou donner la carte

| Situation | À faire | Retour |
|---|---|---|
| Nouveau réseau Thread, par exemple après un changement de routeur | Refaire l'étape 4 | « Terminé », LED allumée 2 s. Les codes des portes sont gardés |
| La carte ne trouve pas le réseau | `python3 reseau.py --etat` | Dit si un réseau est enregistré. Si aucun, refaire l'étape 4 |
| Carte à donner | `esptool.py erase_flash` | Efface tout : réseau, clés et codes des portes |

`reseau.py --effacer` oublie le réseau, mais d'anciennes données peuvent rester lisibles dans la mémoire flash. D'où `erase_flash` avant de donner la carte.

## Mettre à jour

**Oui, sans câble (OTA).** C'est prévu dans le firmware, mais pas encore essayé sur une carte : la durée par Thread reste à mesurer. Garder un câble USB sous la main la première fois.

1. Brancher la carte sur un chargeur USB : la radio reste allumée pendant la mise à jour.
2. Dans Home Assistant, activer « Mode mise à jour » sur l'appareil Garage. La LED reste allumée, avec de brefs creux.
3. Aussitôt, sur l'ordinateur de l'installation : récupérer la nouvelle version du dépôt, puis `esphome run garage-gateway.yaml --no-logs`. Choisir l'envoi par le réseau.
4. La carte redémarre. Vérifier la LED (allumée 2 s), puis chaque porte, en la regardant.

Le mode s'arrête seul après 15 min. Le réseau Thread et les codes des portes sont gardés.

| Problème | Que faire |
|---|---|
| Envoi interrompu | L'ancien firmware reste en place. Recommencer |
| La carte ne répond plus après la mise à jour | La brancher à l'ordinateur et refaire l'étape 3 de l'installation |

Mettre à jour Home Assistant ou le routeur Thread ne demande rien sur la carte. Vérifier ensuite que les boutons des portes sont disponibles.

## Essais et développement

Ces procédures utilisent des scripts et du matériel de mesure. **Elles ne servent pas à l'usage normal.**

- [Carnet d'essais](../essais/README.md) : cinq essais sur le montage ESP32-H2-DevKitM-1, avant de commander les cartes. Ce montage a deux prises USB ; choisir la **native**, pas « UART ». La carte définitive n'en a qu'une.
- [Guide du firmware](../../firmware/gateway/README.md) : montage, codes des portes, essais sur PC.
- [Mesures sur prototype](../../hardware/docs/F-mesures-prototype.md) : batterie, radio, réveil Thread.

### Limites connues

- La LED ne distingue pas « aucun réseau » de « réseau introuvable » : un motif de plus serait difficile à retenir. `reseau.py --etat` donne la réponse.
- « Connectée » veut dire reliée à Thread. Home Assistant peut encore être arrêté : ses boutons sont alors indisponibles.

### Pourquoi l'USB

OpenThread [garde lui-même le réseau](https://openthread.io/reference/group/api-operational-dataset) dans la mémoire de la carte, et ESPHome donne priorité à ce réseau sur celui du firmware. Il manquait seulement un moyen de l'envoyer : [`components/thread_usb/`](../../firmware/gateway/components/thread_usb/protocol.h) lit le port USB déjà utilisé par le journal.

| Autre voie | Pourquoi non |
|---|---|
| Ligne de commande d'OpenThread | ESPHome la [désactive](https://github.com/esphome/esphome/blob/2026.12.3/esphome/components/openthread/__init__.py) : elle se dispute le port USB avec le journal. Elle affiche aussi la clé du réseau |
| Improv, l'appairage d'ESPHome | [Wi-Fi seulement](https://www.improv-wifi.com/serial/) |
| « Joiner » Thread, avec un code sur la carte | Le routeur de bordure doit jouer le « commissioner » ; Home Assistant ne le propose pas pour un appareil ESPHome |

Protections, toutes essayées sur PC :

- Le code n'est affiché ni par l'outil, ni par la carte, ni dans le journal. Il n'est écrit dans aucun fichier.
- Un code abîmé ou incomplet est refusé, et le réseau en place reste inchangé.
- La carte quitte l'ancien réseau **avant** d'enregistrer le nouveau. Sinon, si son redémarrage tardait de plus de 5 s, elle l'enverrait à l'ancien routeur.
- Sans réseau enregistré, la radio Thread reste coupée.

### Coût de la LED

Calculé, pour 1,5 mA dans la LED : environ **6 mAh par an, soit 0,2 % de la consommation au repos**. La moitié vient du mode mise à jour. Le rappel « batterie faible » ajoute 10 µA tant que la batterie n'est pas rechargée. Détail : `python3 firmware/gateway/test/test_led.py --motifs`.
