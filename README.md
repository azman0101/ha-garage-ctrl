# ha-garage-ctrl

Passerelle Matter/Thread → CAME 433,92 MHz pour deux portes de garage.

Matériel (KiCad, JLCPCB, documentation) : [`hardware/`](hardware/README.md). Firmware final : à écrire, voir le [contrat](hardware/docs/E-firmware-home-assistant.md).

## Étapes

1. [ ] [Test radio](firmware/came-test/README.md) réussi sur les deux portes
2. [ ] Réseau Thread vérifié à l'emplacement prévu, avec un appareil Thread quelconque
3. [ ] Module ESP32-H2 [trouvé et acheté](hardware/docs/A-architecture-bom.md#approvisionnement)
4. [ ] Cartes [commandées](hardware/docs/D-simulation-verification-fabrication.md#commande)
5. [ ] Firmware Matter/Thread écrit
6. [ ] Antenne [accordée](hardware/docs/C-routage-rf-antenne.md) et portée mesurée
