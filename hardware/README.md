# Passerelle garage : Thread → CAME 433,92 MHz

Projet KiCad 9, 100 × 50 mm, quatre couches. **Rév. C en revue.** J1 réservé à la pose usine. Voir [changements et première mise en route](docs/DFA-rev-C.md).

**État : prototype jamais fabriqué ni mesuré.** ERC et DRC sans erreur, simulations faites, antenne à accorder, firmware [compilé mais non essayé](../firmware/gateway/README.md).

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
| [G – Boîtier](docs/G-boitier.md) | Cahier des charges pour l'impression 3D |

Pour revue seulement, après contrôle du fabricant : `fab/jlcpcb/garage-gateway-gerbers.zip`. Assemblage de J1 en usine : `garage-gateway-gerbers-assemblage.zip`, BOM et CPL dans `fab/jlcpcb/` ou `fab/seeed/`. À commander : `fab/BOM.csv`.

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
- Le routage s’arrête au premier échec. `TRACE=1` affiche le dernier réseau traité. Utiliser les bibliothèques KiCad 9.0.9.
