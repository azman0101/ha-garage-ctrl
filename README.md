# ha-garage-ctrl

Passerelle Thread → CAME 433,92 MHz pour deux portes de garage.

Matériel (KiCad, JLCPCB, documentation) : [`hardware/`](hardware/README.md). Firmware ESPHome : [`firmware/gateway/`](firmware/gateway/README.md), compilé mais pas encore essayé sur une carte.

## Étapes

1. [ ] [Montage d'essai ESP32-H2](firmware/gateway/README.md) : les deux portes répondent ([essais et mesures](hardware/docs/F-mesures-prototype.md#essai-de-bout-en-bout-avec-le-slzb-mr4u-et-la-bladerf-x40))
2. [ ] Même montage vu par Home Assistant depuis l'emplacement prévu ([Thread avec le SLZB-MR4U](hardware/docs/F-mesures-prototype.md#1-valider-thread-sans-émetteur))
3. [ ] Module ESP32-H2 [trouvé et acheté](hardware/docs/A-architecture-bom.md#approvisionnement)
4. [ ] Cartes [commandées](hardware/docs/D-simulation-verification-fabrication.md#commande)
5. [ ] Firmware validé sur la carte : consommation, batterie, USB
6. [ ] Antenne [accordée](hardware/docs/C-routage-rf-antenne.md) et portée mesurée
