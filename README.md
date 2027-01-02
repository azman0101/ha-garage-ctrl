# ha-garage-ctrl

Passerelle Thread → CAME 433,92 MHz pour deux portes de garage.

> **Carte suivie : la [Rev D](hardware/usb/README.md)**, alimentée par USB, sans batterie. Elle est dessinée, jamais fabriquée : **aucune carte n'est à commander pour l'instant.**

Firmware ESPHome : [`firmware/gateway/`](firmware/gateway/README.md), essayé sur PC mais pas encore sur une carte. Matériel : [`hardware/`](hardware/README.md).

Au quotidien : [utiliser la passerelle](docs/utilisation/README.md) et son [aide-mémoire](docs/utilisation/aide-memoire.pdf).

Pour débuter : [présentation du projet en cinq niveaux](docs/presentation/README.md), avec film et quiz.

## Étapes

1. [ ] [Cinq essais sur un kit ESP32-C6](docs/essais/README.md), jusqu'à ce que les deux portes répondent ([achats](docs/achats/README.md), [mesures détaillées](hardware/docs/F-mesures-prototype.md#essai-de-bout-en-bout-avec-le-slzb-mr4u-et-la-bladerf-x40))
2. [ ] [Carte Rev D](hardware/usb/README.md) commandée : **seulement après ces essais**
3. [ ] Première carte contrôlée au [multimètre](outils/mesures/README.md), puis firmware validé
4. [ ] [Boîtier de la Rev D](hardware/usb/boitier/README.md) imprimé
5. [ ] Antenne accordée dans son boîtier, et portée mesurée

## Vidéos

Une sélection par étape, pour débuter : [guide vidéo](docs/training/GUIDE_VIDEO.md).

## Reste à acheter ou à concevoir

**[Liste d'achats](docs/achats/README.md)** : trois paniers avec prix, pour la Rev D et ses [cinq essais](docs/essais/README.md) ([à imprimer](docs/essais/carnet.pdf)). Le multimètre se relie au Mac : [mesurer avec Claude](outils/mesures/README.md).

Le deuxième panier attend la réussite des essais.

## Ancienne carte

Les révisions A à B.1, sur batterie, sont [archivées](hardware/archive-batterie/README.md).
