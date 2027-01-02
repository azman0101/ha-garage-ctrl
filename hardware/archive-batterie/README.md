# Archive : carte B.1, sur batterie

> **À ne pas commander.** La carte suivie est la [Rev D](../usb/README.md), alimentée par USB. Ce dossier garde le travail fait sur les révisions A, B et B.1, pour mémoire.

**Pourquoi archivée** : il fallait recharger une batterie, et souder à la main le module U1 et la prise J2. Sa partie radio est reprise dans la Rev D.

Aussi archivés : le [firmware](../../firmware/archive-batterie/README.md), la [page et le film](../../docs/archive-batterie/README.md).

Projet KiCad (format 8, vérifié avec 9.0.9), 100 × 50 mm, 2 couches, soudable à la main.

**État : prototype jamais fabriqué ni mesuré.** ERC et DRC sans erreur, simulations faites, antenne à accorder, firmware compilé mais non essayé.

Code fixe CAME 12/24 bits uniquement, deux portes, émission seule.

![Dessus](docs/img/top.png)

| Document | Contenu |
|---|---|
| [A – Architecture](docs/A-architecture-bom.md) | Composants, énergie |
| [B – Schéma](docs/B-schema.md) | Broches, valeurs, [table complète](docs/B2-table-connexions.md), [PDF](docs/schema.pdf) |
| [C – Routage et antenne](docs/C-routage-rf-antenne.md) | 50 Ω, dimensions, réglage, portée |
| [D – Vérification et fabrication](docs/D-simulation-verification-fabrication.md) | Simulations, DRC, commande, assemblage |
| [F – Mesures sur prototype](docs/F-mesures-prototype.md) | Alimentation et charge, jamais faites |
| [G – Boîtier](docs/G-boitier.md) | Modèle 3D, impression, montage, résistance |
| [H – Batterie](docs/H-lipo-ou-aaa.md) | Autonomie, et pourquoi une LiPo |

Dernière révision : **B.1**. Fichiers prévus pour un assemblage partiel : `fab/jlcpcb/garage-gateway-gerbers-assemblage.zip`, avec la BOM et le CPL de `fab/jlcpcb/` ou `fab/seeed/`. Carte nue, montée à la main : `garage-gateway-gerbers.zip`, pièces dans `fab/BOM.csv`.

**Tout en une archive :** `./scripts/archive_fab.sh` crée `fab/garage-gateway-fabrication.zip`, après contrôle ERC/DRC et vérification BOM/CPL. Demande KiCad 9.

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

## Achats prévus à l'époque

**Ne rien acheter de cette liste.** Celle de la Rev D : [achats](../../docs/achats/README.md).

Hypothèse : **assemblage partiel par le fabricant** (JLCPCB ou Seeed). Il fournit et soude 49 pièces. Il reste à souder U1 et J2, puis à ajouter la batterie et le boîtier.

#### Composants

| | Pièce | Quantité | Remarque |
|---|---|---|---|
| ☐ | **U1 : ESP32-H2-WROOM-02C-H4S** | 1 par carte, + 1 de réserve | **Bloquant : à avoir en main avant de commander les cartes.** [Disponibilité et variantes](docs/A-architecture-bom.md#approvisionnement) |
| ☐ | **J2 : JST S2B-PH-K-S** (LCSC C173752) | 1 par carte | Connecteur de batterie coudé, pas de 2 mm |
| ☐ | Fil de cuivre rigide 0,8 à 1 mm, 17,3 cm | 1 | Seulement si l'antenne imprimée ne suffit pas ; R17 est alors déplacée en R18 |
| ☐ | Condensateurs et selfs de réglage, 0805 | 1 lot | Seulement avec un VNA : [valeurs](docs/C-routage-rf-antenne.md#réglage) |

#### Batterie et alimentation

| | Pièce | À respecter |
|---|---|---|
| ☐ | **LiPo 1S 3,7 V, 500 mAh ou plus** (1000 mAh : 2 à 4 mois, [estimation](docs/H-lipo-ou-aaa.md)) | **Circuit de protection intégré**, fiche JST-PH 2 mm. Pas de LiFePO4 |
| ☐ | Chargeur USB 5 V et câble USB-C **avec données** | Le câble sert aussi à charger le firmware |

**Vérifier la polarité au multimètre avant de brancher** : elle n'est pas normalisée. Sur la carte, le + est la broche 1 de J2, marquée « + ».

#### Boîtier à imprimer en 3D

☐ **Modèle prêt, jamais imprimé** : [fichiers, réglages et montage](docs/G-boitier.md). Prévu pour une batterie de 35 × 53 × 6,5 mm. Longueur des fils à valider avec le [gabarit d'essai](boitier/gabarit-fils/README.md). Couvercle **clair**, pour voir les LED.

| | Pièce | Remarque |
|---|---|---|
| ☐ | Filament PETG ([ASA si le boîtier chauffe](docs/G-boitier.md#matériau-et-résistance)) | **Sans carbone ni charge métallique**, qui bloqueraient la radio |
| ☐ | 4 vis M2.5 × 8 et 4 écrous M2.5, en nylon | Pas de métal près des antennes |
| ☐ | Un peu de mousse fine | Caler la batterie sans la serrer |

## Vidéos prévues avant de souder

<!-- videos:avant-de-souder:debut (généré, modifier docs/training/videos.yaml) -->

1. [Soldering Crash Course: Basic Techniques, Tips and Advice!](https://www.youtube.com/watch?v=6rmErwU5E-k&t=169s) (wermy, EN, 16:11) : les bases
2. [SparkFun: How to Solder Castellated Vias](https://www.youtube.com/watch?v=rGvvwXrv310&t=307s) (SparkFun Electronics, EN, 10:32) : les bords de U1
3. [Different Techniques of Soldering IC Thermal Pads](https://www.youtube.com/watch?v=ADrIWwEWF44&t=65s) (Kaamos Tech, EN, 19:13) : le dessous de U1
4. [Life Changing Tips for Wicking Solder](https://www.youtube.com/watch?v=IjOh5ShVX_w&t=87s) (nanofix, EN, 21:12) : retirer un pont
5. [Safe Circuit Board Power-Up: Troubleshoot like a Pro](https://www.youtube.com/watch?v=M1B4t4Ukrwk&t=43s) (Altium Academy, EN, 9:38) : première mise sous tension

*Vidéos non visionnées. Transcription lue : 5 sur 5. Les autres passages viennent des chapitres YouTube.*

<!-- videos:avant-de-souder:fin -->
