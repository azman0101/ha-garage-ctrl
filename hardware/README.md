# Passerelle garage : Thread → CAME 433,92 MHz

> **Carte sur batterie en pause : ne pas commander la rev B.1.** La nouvelle référence est la [carte USB](usb/README.md), sans batterie, en préparation.

Projet KiCad (format 8, vérifié avec 9.0.9), 100 × 50 mm, 2 couches, soudable à la main.

**État : prototype jamais fabriqué ni mesuré.** ERC et DRC sans erreur, simulations faites, antenne à accorder, firmware [compilé mais non essayé](../firmware/archive-batterie/README.md).

Code fixe CAME 12/24 bits uniquement, deux portes, émission seule.

![Dessus](docs/img/top.png)

| Document | Contenu |
|---|---|
| [A – Architecture](docs/A-architecture-bom.md) | Composants, énergie |
| [B – Schéma](docs/B-schema.md) | Broches, valeurs, [table complète](docs/B2-table-connexions.md), [PDF](docs/schema.pdf) |
| [C – Routage et antenne](docs/C-routage-rf-antenne.md) | 50 Ω, dimensions, réglage, portée |
| [D – Vérification et fabrication](docs/D-simulation-verification-fabrication.md) | Simulations, DRC, commande, assemblage |
| [E – Firmware](docs/E-firmware-home-assistant.md) | Trames CAME, deux portes, Home Assistant |
| [F – Mesures sur prototype](docs/F-mesures-prototype.md) | Alimentation, charge, radio |
| [G – Boîtier](docs/G-boitier.md) | Modèle 3D, impression, montage, résistance |
| [H – Batterie](docs/H-lipo-ou-aaa.md) | Autonomie, et pourquoi une LiPo |

Dernière révision : **B.1, en pause, à ne pas commander**. Pour mémoire, assemblage partiel : envoyer `fab/jlcpcb/garage-gateway-gerbers-assemblage.zip`, avec la BOM et le CPL de `fab/jlcpcb/` ou `fab/seeed/`. Carte nue, montée à la main : `garage-gateway-gerbers.zip`, pièces dans `fab/BOM.csv`.

**Tout en une archive :** `./scripts/archive_fab.sh` (ou `/archive-fabrication` dans Claude Code) crée `fab/garage-gateway-fabrication.zip`, après contrôle ERC/DRC et vérification BOM/CPL. Demande KiCad 9.

## Tout régénérer

`scripts/circuit.py` est la source unique des composants, des connexions et de la BOM. **`gen_pcb.py` écrase la carte** : ne pas le relancer après des retouches manuelles.

```bash
sudo apt install kicad ngspice && pip install numpy numba scipy pillow
python3 scripts/gen_footprints.py && python3 scripts/gen_schematic.py
python3 scripts/gen_docs.py && python3 scripts/gen_pcb.py   # ~2 min
./scripts/export_fab.sh
```

- `gen_pcb.py` et `gen_assemblage.py` demandent le Python qui possède le module `pcbnew` (sous Linux : `/usr/bin/python3`), avec les paquets `pip` ci-dessus.
- Bibliothèques KiCad ailleurs que dans `/usr/share/kicad` : définir `KICAD9_SYMBOL_DIR` et `KICAD9_FOOTPRINT_DIR`.
- `ESSAIS=10` limite le nombre de tentatives de routage (14 par défaut).
