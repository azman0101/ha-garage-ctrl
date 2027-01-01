# Plan : tout régler depuis Home Assistant

**Statut : plan seulement, rien n'est codé ici.** Il vise la carte USB. Il complète le [plan d'installation](plan-integration.md).

**Règle** : une valeur est réglable, sauf si la changer casse le protocole, met une porte en danger ou demande un fer à souder. Chaque exception a sa raison ci-dessous.

## Principes

- **Les réglages vivent dans la carte**, pas dans Home Assistant. Ils survivent à une coupure, et BOOT les suit sans réseau.
- **La carte contrôle tout** : bornes et combinaisons. Une valeur refusée ne change rien, et Home Assistant réaffiche l'ancienne.
- **Au démarrage**, une valeur enregistrée hors bornes est remplacée par la valeur par défaut.
- **Un bouton « Réglages par défaut »** remet tout, sauf les codes des portes et le réseau Thread.
- **Changer un réglage n'émet jamais** vers une porte.

## Valeurs réglables

| Réglage | Aujourd'hui, figé | Sens | Bornes | Défaut sur USB |
|---|---|---|---|---|
| **Portes** | | | | |
| Nom | « Porte 1 », « Porte 2 » | Nom affiché | Libre, **dans Home Assistant** | Inchangé |
| Porte active | Toujours | Désactivée, elle refuse Home Assistant et BOOT | Oui / non | Oui |
| Code | Tiré au hasard au premier démarrage | Ce que le moteur reconnaît | 12 ou 24 bits, différent de l'autre porte | Tiré au hasard |
| Longueur du code | 24 bits | 12 bits pour les anciens moteurs TOP | 12 ou 24 | 24 |
| Nouveau code | Impossible sans donner sa valeur | Tire un nouveau code. **Le moteur devra être réappris** | Seulement si « Autoriser l'apprentissage » est actif : 5 min, puis arrêt seul | Arrêté |
| **Ordres et radio** | | | | |
| Âge maximal d'un ordre | 5 s | Au-delà, l'ordre est refusé | **2 à 5 s, jamais plus** | 5 s |
| Réactivité | 1 s, ou 2 s (PR 46) | Rythme d'écoute Thread | Immédiate, 1 s, 2 s | **Immédiate** |
| Répétitions de la trame | 20, environ 1 s en 24 bits | Plus : le moteur reçoit mieux, l'émission dure plus longtemps | 5 à 40, et **2 s d'émission au plus** | 20 |
| Puissance Thread | 9 dBm | Portée vers le routeur, pas vers la porte | 0 à 10 dBm | 9 dBm |
| **Bouton et LED** | | | | |
| BOOT, 1 appui | Porte 1 | Action du geste | Rien, porte 1, porte 2 | Porte 1 |
| BOOT, 2 appuis | Porte 2 | Action du geste | Rien, porte 1, porte 2 | Porte 2 |
| LED active | Toujours | Éteinte, elle ne signale plus rien, même une panne | Oui / non | Oui |
| Durée d'affichage | 120 s | Recherche du réseau, au démarrage ou après une perte | 10 à 600 s | 120 s |
| **Maintenance** | | | | |
| Durée du mode mise à jour | 15 min | Écoute continue pendant la mise à jour | 5 à 60 min | 15 min |
| Redémarrage sans Home Assistant | 1 h | Relance la carte si personne ne s'y connecte | Jamais, ou 1 à 24 h | 1 h |
| Niveau du journal | DEBUG | Détail des messages | Erreurs, alertes, infos, débogage | Infos |

**Combinaisons refusées.** Une écoute lente demande du temps : chaque ordre attend deux réveils.

| Réactivité | Attente calculée | Âge maximal minimum |
|---|---|---|
| Immédiate | presque nulle | 2 s |
| 1 s | 1 à 2 s | 3 s |
| 2 s | 2 à 4 s | 5 s |

Sans cette règle, tous les ordres pourraient être refusés sans raison visible.

## Valeurs qui restent fixes

| Valeur | Où | Pourquoi |
|---|---|---|
| Plafond de 5 s sur l'âge d'un ordre | `orders.yaml` | **Sécurité** : une porte ne doit pas bouger longtemps après l'appui |
| Plafond de 2 s sur une émission | `came_tx.h` | **Sécurité** et partage de la bande 433 MHz |
| Ticket à usage unique | `order.h` | **Sécurité** : un ordre rejoué est refusé |
| Durée de base de 320 µs, synchronisation, format | `came.h` | Protocole CAME : une autre valeur ne commande plus rien |
| Anti-rebond de 10 ms, lecture toutes les 30 ms, durées des appuis | `led.yaml` | **Sécurité** : d'autres valeurs ont fait ouvrir la mauvaise porte aux essais sur PC |
| Appui long de 2 s : affiche l'état | `led.yaml` | Doit toujours marcher, pour dépanner |
| Attente de 5 ms avant l'émission | `came_tx.h` | Démarrage de l'émetteur |
| Rythmes de la LED | `led.h` | Langage décrit dans le guide et l'aide-mémoire |
| Broches, 433,92 MHz, puissance 433 MHz | carte | Matériel. La puissance dépend de la résistance R16 |
| Nombre de portes : 2 | partout | Décision du projet |
| Canal et identifiants Thread | reçus par USB | Viennent du réseau, pas d'un choix |
| Clé de l'API, mot de passe de mise à jour | `secrets.yaml` | Secrets : hors des réglages, voir le [plan d'installation](plan-integration.md#à-vérifier-avant-de-coder) |

Propres à l'ancienne carte sur batterie, donc supprimés : seuils de 3,4 et 3,5 V, mesure chaque heure, rapport ×2, veille profonde d'une heure.

**Dans `garage.yaml`**, trois valeurs sont figées : le numéro de porte, le préfixe `garage_gateway` et l'interrupteur `switch.garage_mode_mise_a_jour`. Renommer cet interrupteur rend les boutons indisponibles. L'intégration dédiée supprime le fichier, donc le problème.

## Les codes des portes

Un code peut être rejoué par n'importe qui : il se traite comme un mot de passe.

**Problème actuel**, lu dans le code de Home Assistant 2026.12.4 :

- L'historique garde par défaut tous les appels d'action, **avec leurs données**. Un code envoyé par `set_code` finit donc dans la base, puis dans les sauvegardes.
- `show_codes` écrit les codes dans le journal, et rien ne réserve cette action aux administrateurs.

| | Avant l'intégration dédiée | Avec l'intégration dédiée |
|---|---|---|
| Créer un code | Bouton « Nouveau code » : rien à voir, rien à copier | Idem |
| Imposer ou lire un code | **Par le câble USB**, comme le réseau Thread | Page réservée aux administrateurs, code masqué, bouton « Afficher » |
| Actions `set_code` et `show_codes` | Supprimées | Toujours absentes |

Règles pour l'intégration :

- contrôler le droit d'administrateur **côté serveur**, pas seulement dans la page ;
- parler à la carte par sa connexion, **sans passer par une action Home Assistant**, qui serait enregistrée ;
- ne créer ni entité, ni attribut, ni message de journal contenant un code ;
- ne pas l'ajouter au fichier de diagnostic ;
- masquer à nouveau le code au bout de 30 s.

## Qui fait quoi

| Besoin | ESPHome seul | Intégration dédiée |
|---|---|---|
| Afficher et modifier les réglages du tableau | **Oui** : listes, nombres et interrupteurs, dans « Configuration » de l'appareil | Inutile |
| Garder les réglages, contrôler bornes et combinaisons | **Oui**, dans la carte | Inutile |
| Nommer les portes | **Oui**, par le renommage de Home Assistant | Un nom choisi à l'installation |
| Lire ou imposer un code sans trace | Non, sauf par USB | **Nécessaire** |
| Réserver un écran aux administrateurs | Non | **Nécessaire** |
| Boutons « Porte 1 » et « Porte 2 » sans `garage.yaml` | Non : le ticket demande un échange | **Nécessaire** |
| Guider l'apprentissage pas à pas | Non | **Nécessaire** |

La première colonne peut donc arriver avec le firmware de la carte USB, sans attendre l'intégration.

## Terminé quand

- Chaque ligne du premier tableau se règle dans Home Assistant et survit à un redémarrage.
- Une valeur juste hors bornes, une combinaison interdite et une mémoire abîmée sont essayées : la carte garde ou reprend une valeur sûre.
- Après un essai complet, une recherche du code dans la base, les journaux, les traces et le diagnostic de Home Assistant ne trouve rien.
- Un compte non administrateur ne peut ni lire ni changer un code, y compris par l'API.
