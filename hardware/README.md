# Passerelle garage : Matter/Thread → CAME 433,92 MHz

Projet KiCad (format 8, vérifié avec 9.0.9), 100 × 50 mm, 2 couches, soudable à la main.

**État : prototype jamais fabriqué ni mesuré.** ERC et DRC sans erreur, simulations faites, antenne à accorder, firmware à écrire.

![Dessus](docs/img/top.png)

| Document | Contenu |
|---|---|
| [0 – Évaluation](docs/0-evaluation-du-prompt.md) | Contradictions du prompt, vérification des affirmations de l'autre agent |
| [A – Architecture](docs/A-architecture-bom.md) | Choix, composants, énergie |
| [B – Schéma](docs/B-schema.md) | Broches, valeurs, [table complète](docs/B2-table-connexions.md), [PDF](docs/schema.pdf) |
| [C – Routage et antenne](docs/C-routage-rf-antenne.md) | 50 Ω, dimensions, réglage, portée |
| [D – Vérification et fabrication](docs/D-simulation-verification-fabrication.md) | Simulations, DRC, commande JLCPCB, assemblage |
| [E – Firmware](docs/E-firmware-home-assistant.md) | Trames CAME, deux portes, Home Assistant |

À envoyer à JLCPCB : `fab/jlcpcb/garage-gateway-gerbers.zip`. À commander : `fab/BOM.csv`.

## Tout régénérer

`scripts/circuit.py` est la source unique. **`gen_pcb.py` écrase la carte** : ne pas le relancer après des retouches manuelles.

```bash
sudo apt install kicad ngspice && pip install numpy numba scipy pillow
python3 scripts/gen_footprints.py && python3 scripts/gen_schematic.py
python3 scripts/gen_docs.py && python3 scripts/gen_pcb.py   # python fourni avec KiCad
./scripts/export_fab.sh
```
