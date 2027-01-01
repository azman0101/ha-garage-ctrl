# Utiliser la passerelle

Du premier démarrage au changement de réseau. **Essayé sur PC seulement** : OpenThread et ESPHome réels, radio, port USB et LED simulés. Rien n'est mesuré sur une carte.

À garder près du boîtier : [aide-mémoire d'une page](aide-memoire.pdf).

## La LED de statut (D2)

Éteinte en usage normal. Elle parle au démarrage, en cas de panne, ou quand on **tient BOOT 2 s**. D1 est à part : elle signale seulement la charge.

| Motif | Sens | Que faire |
|---|---|---|
| Un éclat par seconde | Cherche le réseau Thread, ou n'en a pas | `python3 reseau.py --etat` dit lequel des deux |
| Allumée 2 s, puis éteinte | Connectée | Rien |
| Scintille 2 s | Ordre refusé : trop ancien, ou émission impossible | Regarder la porte, puis réessayer |
| Deux éclats, pause | Batterie faible (moins de 3,5 V) | Recharger |
| Allumée, brefs creux | Mode mise à jour (15 min) | Mettre à jour, ou attendre |

Les motifs diffèrent par leur rythme, pas par la couleur. Si plusieurs états s'appliquent : mise à jour, puis batterie, puis réseau.

## Le bouton BOOT

| Geste | Effet |
|---|---|
| 1 appui court | **Porte 1** |
| 2 appuis courts | **Porte 2** |
| Tenir 2 s ou plus | Affiche l'état. **Ne commande jamais une porte** |

La commande part 1 s après le dernier relâchement. La LED est allumée pendant l'émission. Ne pas tenir BOOT en appuyant sur RESET : la carte attendrait un firmware, LED éteinte. Appuyer de nouveau sur RESET pour en sortir.

## Le parcours

### Première installation

| | Étape | Retour |
|---|---|---|
| 1 | Installer ESPHome, récupérer le dépôt | |
| 2 | Créer `secrets.yaml` : clé de l'API et mot de passe | |
| 3 | Brancher la carte, `esphome run …` | Un éclat par seconde, pendant 2 min |
| 4 | `python3 reseau.py`, coller le code du réseau Thread | « Terminé » à l'écran, LED allumée 2 s |
| 5 | Ajouter « Garage » dans Home Assistant | L'appareil devient disponible |
| 6 | Copier `garage.yaml`, redémarrer Home Assistant | « Porte 1 » et « Porte 2 » apparaissent |
| 7 | [Apprendre chaque porte au moteur](../../firmware/gateway/README.md#apprendre-aux-moteurs) avec BOOT | LED allumée pendant l'émission |

### Ensuite

| Situation | À faire | Retour |
|---|---|---|
| Commander une porte | Bouton dans Home Assistant | La LED reste éteinte. En cas de refus : message dans Home Assistant, et elle scintille |
| Recharger | Brancher l'USB, tous les 5 à 7 mois (estimation) | D1 allumée pendant la charge |
| **Changer de réseau Thread** | `python3 reseau.py` avec le nouveau code | « Terminé », LED allumée 2 s. Les codes des portes sont gardés |
| Perte du réseau | Vérifier le routeur de bordure. La carte réessaie seule | Un éclat par seconde pendant 2 min, puis en tenant BOOT |
| Batterie vide (moins de 3,4 V) | Recharger | Deux éclats trois fois, une fois par heure. Aucune porte ne répond |
| Carte à donner | `esptool.py erase_flash` | Efface tout : réseau, clés et codes des portes |

`reseau.py --effacer` oublie le réseau, mais d'anciennes données peuvent rester lisibles dans la mémoire flash. D'où `erase_flash` avant de donner la carte.

## Ce qui a changé

| | Avant | Maintenant |
|---|---|---|
| Code du réseau Thread | Écrit dans un fichier, puis compilé dans le firmware | Envoyé par USB, sans fichier |
| Changer de réseau | 4 étapes : modifier `secrets.yaml`, ajouter `force_dataset`, compiler, charger. Sans `force_dataset`, [ESPHome garde l'ancien réseau](https://github.com/esphome/esphome/blob/2026.12.3/esphome/components/openthread/openthread_esp.cpp) et ne le dit que dans le journal | 1 commande |
| Situations signalées par la LED | 1 : émission | 5 états, plus l'émission au bouton BOOT |
| Savoir si la carte est connectée | Journal par USB | Tenir BOOT 2 s |
| Ordre refusé | Message dans Home Assistant | Idem, et la LED scintille |

**Points encore gênants**

- L'installation demande un ordinateur, une ligne de commande et un redémarrage de Home Assistant. Cela se fait une fois.
- La LED ne distingue pas « aucun réseau » de « réseau introuvable » : un motif de plus serait difficile à retenir.
- « Connectée » veut dire reliée à Thread. Home Assistant peut encore être arrêté : ses boutons sont alors indisponibles.

## Pourquoi l'USB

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

## Coût de la LED

Calculé, pour 1,5 mA dans la LED : environ **6 mAh par an, soit 0,4 % de la consommation au repos**. La moitié vient du mode mise à jour. Le rappel « batterie faible » ajoute 10 µA tant que la batterie n'est pas rechargée. Détail : `python3 firmware/gateway/test/test_led.py --motifs`.
