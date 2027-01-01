# ha-garage-ctrl

Passerelle Thread → CAME 433,92 MHz pour deux portes de garage.

> **Carte sur batterie en pause : ne pas commander la rev B.1.** Ne pas acheter non plus sa batterie, ni le kit ESP32-H2. La nouvelle référence est la [carte USB](hardware/usb/README.md), sans batterie, en préparation.

Matériel de la carte sur batterie (KiCad, JLCPCB, documentation) : [`hardware/`](hardware/README.md). Firmware ESPHome : [`firmware/gateway/`](firmware/gateway/README.md), compilé mais pas encore essayé sur une carte.

Au quotidien : [utiliser la passerelle](docs/utilisation/README.md) et son [aide-mémoire](docs/utilisation/aide-memoire.pdf).

Pour débuter : [présentation du projet en sept niveaux](docs/presentation/README.md), avec film, quiz et images d'assemblage.

## Étapes

1. [ ] [Montage d'essai ESP32-H2](docs/essais/README.md) : cinq essais, jusqu'à ce que les deux portes répondent ([essais et mesures](hardware/docs/F-mesures-prototype.md#essai-de-bout-en-bout-avec-le-slzb-mr4u-et-la-bladerf-x40))
2. [ ] Même montage vu par Home Assistant depuis l'emplacement prévu ([Thread avec le SLZB-MR4U](hardware/docs/F-mesures-prototype.md#1-valider-thread-sans-émetteur))
3. [ ] Module ESP32-H2 [trouvé et acheté](hardware/docs/A-architecture-bom.md#approvisionnement)
4. [ ] Cartes [commandées](hardware/docs/D-simulation-verification-fabrication.md#commande)
5. [ ] Firmware validé sur la carte : consommation, batterie, USB
6. [ ] Boîtier [dessiné](hardware/docs/G-boitier.md) et imprimé
7. [ ] Antenne [accordée](hardware/docs/C-routage-rf-antenne.md) dans son boîtier, et portée mesurée

## Vidéos à regarder avant de souder

<!-- videos:avant-de-souder:debut (généré, modifier docs/training/videos.yaml) -->

1. [Soldering Crash Course: Basic Techniques, Tips and Advice!](https://www.youtube.com/watch?v=6rmErwU5E-k&t=169s) (wermy, EN, 16:11) : les bases
2. [SparkFun: How to Solder Castellated Vias](https://www.youtube.com/watch?v=rGvvwXrv310&t=307s) (SparkFun Electronics, EN, 10:32) : les bords de U1
3. [Different Techniques of Soldering IC Thermal Pads](https://www.youtube.com/watch?v=ADrIWwEWF44&t=65s) (Kaamos Tech, EN, 19:13) : le dessous de U1
4. [Life Changing Tips for Wicking Solder](https://www.youtube.com/watch?v=IjOh5ShVX_w&t=87s) (nanofix, EN, 21:12) : retirer un pont
5. [Safe Circuit Board Power-Up: Troubleshoot like a Pro](https://www.youtube.com/watch?v=M1B4t4Ukrwk&t=43s) (Altium Academy, EN, 9:38) : première mise sous tension

*Vidéos non visionnées. Transcription lue : 5 sur 5. Les autres passages viennent des chapitres YouTube.*

<!-- videos:avant-de-souder:fin -->

Toutes les autres, classées par étape : [guide vidéo](docs/training/GUIDE_VIDEO.md).

## Reste à acheter ou à concevoir

Hypothèse : **assemblage partiel par le fabricant** (JLCPCB ou Seeed). Il fournit et soude 49 pièces. Il reste à souder U1 et J2, puis à ajouter la batterie et le boîtier.

### Composants

| | Pièce | Quantité | Remarque |
|---|---|---|---|
| ☐ | **U1 : ESP32-H2-WROOM-02C-H4S** | 1 par carte, + 1 de réserve | **Bloquant : à avoir en main avant de commander les cartes.** [Disponibilité et variantes](hardware/docs/A-architecture-bom.md#approvisionnement) |
| ☐ | **J2 : JST S2B-PH-K-S** (LCSC C173752) | 1 par carte | Connecteur de batterie coudé, pas de 2 mm |
| ☐ | Fil de cuivre rigide 0,8 à 1 mm, 17,3 cm | 1 | Seulement si l'antenne imprimée ne suffit pas ; R17 est alors déplacée en R18 |
| ☐ | Condensateurs et selfs de réglage, 0805 | 1 lot | Seulement avec un VNA : [valeurs](hardware/docs/C-routage-rf-antenne.md#réglage) |

### Batterie et alimentation

| | Pièce | À respecter |
|---|---|---|
| ☐ | **LiPo 1S 3,7 V, 500 mAh ou plus** (1000 mAh : 2 à 4 mois, [estimation](hardware/docs/H-lipo-ou-aaa.md)) | **Circuit de protection intégré**, fiche JST-PH 2 mm. Pas de LiFePO4 |
| ☐ | Chargeur USB 5 V et câble USB-C **avec données** | Le câble sert aussi à charger le firmware |

**Vérifier la polarité au multimètre avant de brancher** : elle n'est pas normalisée. Sur la carte, le + est la broche 1 de J2, marquée « + ».

### Outillage

| | Outil | Usage |
|---|---|---|
| ☐ | Fer à souder réglable, panne fine | Bords de U1, J2 |
| ☐ | Étain, flux, tresse à dessouder | Idem |
| ☐ | Air chaud et pâte à souder | Pastille centrale de U1 ; sinon, la chauffer au fer par les 3 trous au dos |
| ☐ | Multimètre | Courts-circuits, polarité, 3,3 V |
| ☐ | Alimentation réglable, limitée à 50 mA | Première mise sous tension |
| ☐ | Loupe, pince fine, protection antistatique | Contrôle des soudures |
| ☐ | Cutter de précision et NanoVNA | Facultatif : accord de l'antenne |

Pas besoin de pochoir : le fabricant s'en charge.

### Boîtier à imprimer en 3D

☐ **Modèle prêt, jamais imprimé** : [fichiers, réglages et montage](hardware/docs/G-boitier.md). Prévu pour une batterie de 35 × 53 × 6,5 mm. Longueur des fils à valider avec le [gabarit d'essai](hardware/boitier/gabarit-fils/README.md). Couvercle **clair**, pour voir les LED.

| | Pièce | Remarque |
|---|---|---|
| ☐ | Filament PETG ([ASA si le boîtier chauffe](hardware/docs/G-boitier.md#matériau-et-résistance)) | **Sans carbone ni charge métallique**, qui bloqueraient la radio |
| ☐ | 4 vis M2.5 × 8 et 4 écrous M2.5, en nylon | Pas de métal près des antennes |
| ☐ | Un peu de mousse fine | Caler la batterie sans la serrer |

### Pour les essais avant commande

Déroulé : [carnet d'essais](docs/essais/README.md), une page par essai, [à imprimer](docs/essais/carnet.pdf) ou à lire sur téléphone.

| | Matériel | Remarque |
|---|---|---|
| ☐ | **ESP32-H2-DevKitM-1-N4S** | Pas l'ancienne « N4 », [déconseillée par Espressif](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32h2/esp32-h2-devkitm-1/user_guide.html) |
| ☐ | Émetteur FS1000A **433,92 MHz**, 1 + 1 de réserve | Ni 315 ni 868. Le récepteur vendu avec ne sert pas |
| ☐ | Fil de cuivre rigide, environ 20 cm | À couper à 17,3 cm, bien droit : antenne du FS1000A |
| ☐ | 3 fils de liaison femelle-femelle, + réserve | VCC → J1-14 (5V), GND → J1-13 (G), DATA → J3-4 (GPIO10) |
| ☐ | Câble USB-C **avec données** | Certains câbles ne font que charger |
| ☐ | Routeur de bordure Thread | Par exemple SLZB-MR4U ou Connect ZBT-2 |
