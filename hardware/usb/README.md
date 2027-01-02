# Carte Rev D

**La carte suivie** : alimentée par USB, sans batterie. Elle remplace la B.1, [archivée](../archive-batterie/README.md). La révision C, à quatre couches, a été [rejetée](https://github.com/azman0101/ha-garage-ctrl/pull/26).

**État : carte dessinée, jamais fabriquée.** Rien à commander, rien de mesuré. Les chiffres viennent des fiches techniques et de calculs.

Schéma : [PDF](docs/schema.pdf) · [toutes les liaisons](docs/table-connexions.md) · [BOM](fab/BOM.csv)

```
USB-C ─ F1 fusible ─ D3 surtension ─ U3 régulateur 3,3 V ─ U1 ESP32-C6 ─ Thread 2,4 GHz
   └─ D+/D- ─ U4 protection ESD ────────────────────────────┘ │ ordre, alimentation
                                                              ▼
                                                 U5 émetteur 433,92 MHz ◄─ Q3
                                                    ├─ antenne imprimée
                                                    └─ fil de 17,3 cm (secours)
```

## Exigences

| | Exigence | Vérifié par | Résultat |
|---|---|---|---|
| E1 | Fonctionne sur tout chargeur USB-C de 5 V et 0,5 A ou plus | Fiche du C6 : 382 mA au plus, et 15 mA pour l'émetteur et la LED | **397 mA** au plus |
| E2 | Rail 3,3 V toujours au-dessus de 3,0 V, chargeur à 4,75 V et câble médiocre | `sim/alimentation.py` | **3,24 V** au pire |
| E3 | Régulateur sous 125 °C dans un boîtier à 50 °C | Calcul, 120 °C/W | **72 °C** en écoute permanente |
| E4 | Branchement à chaud sans dépasser 18 V à l'entrée du régulateur | `sim/alimentation.py` | **7,1 V** |
| E5 | 10 µF au plus sur l'entrée USB | Schéma | **5,7 µF** |
| E6 | Une porte ne bouge jamais seule, même à la mise sous tension | Schéma : R14 coupe l'émetteur, R15 garde l'ordre à 0 | À mesurer |
| E7 | BOOT utilisable sans réseau ; réglages gardés après une coupure | [Firmware](../../firmware/gateway/README.md) | Essayé sur PC |
| E8 | Firmware récupérable même si l'USB ne répond plus | BOOT et RESET, puis J4 | Schéma fait |
| E9 | Toutes les pièces posées en usine | Stock JLCPCB | **39 pièces, 28 références** |
| E10 | Partie radio 433 MHz identique à la B.1 | Comparaison des deux listes, et `sim/check_sims.py` | 21 pièces identiques |

**Coupure de courant** : la carte s'arrête, c'est accepté. La télécommande d'origine reste le secours.

**Consommation** : environ 0,5 W en écoute permanente, soit 4 kWh par an, hors pertes du chargeur (calcul).

## Choix des pièces

| Pièce | Choix | Raison |
|---|---|---|
| U1 | ESP32-C6-WROOM-1-N8 | Thread, posé en usine, 2 272 en stock. La version de 4 Mo n'en a que 262. Wi-Fi possible plus tard, sans changer la carte |
| U3 | LDL1117S33R | 1,2 A, chute de 0,6 V au plus, accepte 18 V. Un régulateur à découpage chaufferait moins mais ajouterait du bruit radio, pour 0,18 W à gagner |
| F1 | Fusible réarmable 0,75 A | Coupe un court-circuit, puis se rétablit seul |
| D3 | SMF5.0A | Absorbe la surtension du branchement |
| U4 | USBLC6-2SC6 | Protège les données USB. Alimentée après F1 |
| Q3 | AO3401A | Coupe l'émetteur entre deux ordres, comme sur la B.1 |

**Un chargeur défectueux à 9 ou 12 V** devrait déclencher D3 puis F1. Ce n'est ni simulé ni essayé : ne pas compter dessus.

Retirés : chargeur de batterie, connecteur J2, mesure de tension, détection USB et LED de charge.

## Broches

| Broche | Fonction | État au démarrage |
|---|---|---|
| IO10 | Signal de l'émetteur | Libre : R15 le tient à 0 |
| IO11 | Alimentation de l'émetteur, active à 0 | Libre : R14 le tient à 1, émetteur coupé |
| IO18 | LED de statut | Léger courant possible, sans effet |
| IO9 | BOOT | R12 à 1 : démarrage normal. Appuyé : mode téléchargement |
| IO8 | Aucune | R11 à 1 : exigé par le mode téléchargement |
| IO12, IO13 | Données USB | Réservées à l'USB |
| IO16, IO17 | UART de secours | Messages de démarrage |
| EN | RESET | R20 et C17 retardent le démarrage d'environ 10 ms |
| IO4, IO5, IO15 | Aucune | Broches de démarrage laissées libres : elles ne règlent que le mode SDIO et le JTAG, inutilisés |

Source : [fiche du module](https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf) v1.4, chapitres 3, 4 et 9.

## Placement et pistes

![Pièces sur la carte, vue de dessus](docs/carte.png)

Carte de 100 × 50 mm, 2 couches, pièces sur une seule face, 4 trous M2,5. La prise, le quartz Y1 et le module sont dessinés en gris, faute de modèle 3D.

| Choix | Raison |
|---|---|
| Partie radio 433 MHz aux mêmes positions que la B.1, même surface de masse | Les calculs d'antenne restent la meilleure base. **L'antenne sera à accorder de nouveau** : les pièces voisines et le câble USB ont changé |
| Module au bord droit, **carte découpée autour de son antenne** | Sans la découpe, l'antenne perdrait 10 dB : [simulation](#antenne-thread-et-wi-fi). Elle reste à 55 mm de l'antenne 433 MHz |
| Prise USB en haut, boutons en bas | Les broches USB et BOOT sont sur des bords opposés du module. Des liaisons courtes, et un câble loin des doigts |
| LED entre BOOT et RESET | Visible pendant qu'on tient BOOT pour lire l'état |
| Régulateur au centre, loin du quartz | La grande zone de cuivre libre évacue la chaleur |
| J4 en bas | Accès au fer à souder, en secours seulement |

De chaque côté de la découpe reste une patte de 10 mm en haut et de 9 mm en bas, avec un trou M2,5. **Le boîtier tient la carte sans vis** : les quatre trous servent au gabarit d'essai, ou à fixer la carte sans boîtier. Dans ce cas, vis en **nylon** à droite, près de l'antenne Thread.

Pistes :

| Choix | Raison |
|---|---|
| Rien au dos sous le quartz ni sous la ligne 433 MHz | Un ordre qui passerait là perturberait la fréquence ou l'antenne |
| Aucune piste entre le module et son antenne | Garder l'antenne Thread dégagée |
| 5 V et 3,3 V en 0,5 mm ou plus | Peu de chute de tension. Seule la sortie de la prise est plus fine, sur 3 mm |
| Languette du régulateur soudée en plein sur 1 cm² de cuivre | Évacuer sa chaleur |

`scripts/check_carte.py` contrôle ces choix.

## Antenne Thread et Wi-Fi

**Elle est déjà embarquée sur le module ESP32-C6**, imprimée par Espressif : nous n'avons pas à la dessiner, contrairement à l'antenne 433 MHz. La découpe retire la carte dessous, pas l'antenne, qui dépasse au-dessus du vide.

Elle sert aux deux : même bande, de 2 400 à 2 484 MHz. **Elle convient, à condition de découper la carte autour.** Espressif le [recommande](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html) aussi.

| Placement simulé | Perte au pire dans la bande |
|---|---|
| Antenne hors de la carte, conseil d'Espressif | 0 dB (référence) |
| Carte pleine sous l'antenne, même sans cuivre | **10,3 dB** : trois fois moins de portée à vue |
| **Carte découpée, 6,5 mm de chaque côté (retenu)** | **0,0 dB** |
| La même, dans le boîtier | 0,4 dB |
| La même, avec câble USB, deux vis et un mur en plâtre | 1,4 dB |

Méthode : calcul du champ en 3D (FDTD), avec le tracé de l'antenne tiré du modèle 3D officiel d'Espressif. Un dipôle témoin tombe à moins de 3 % de la théorie, et un maillage plus fin change la fréquence de 0,5 % et les pertes de moins de 0,1 dB.

**Limites :**

- **Simulé, pas mesuré.** Le circuit interne du module n'est pas publié : il est supposé réglé pour le placement conseillé. Les écarts entre placements sont plus sûrs que les valeurs seules.
- Le boîtier laisse 5 mm au moins autour de l'antenne, pour 15 mm conseillés. Le calcul donne une perte faible, à confirmer par les [mesures](../docs/F-mesures-prototype.md).
- L'antenne 433 MHz, la main et les meubles ne sont pas dans le modèle. Un mur en béton armé ou une plaque de métal derrière la carte gênerait davantage.

**Wi-Fi** : la carte et l'alimentation le permettent (E1, E2). Le firmware reste en Thread.

## Boîtier

[Deux pièces clipsées, 115 × 65 × 16,6 mm](boitier/README.md), à poser ou à visser au mur.

## Fabrication

**Ne rien commander** tant qu'un kit ESP32-C6 n'a pas réussi Thread et l'ouverture des deux portes.

| Fichier | Usage |
|---|---|
| `fab/jlcpcb/garage-gateway-usb-gerbers.zip` | Gerbers, communs aux deux fabricants |
| `fab/jlcpcb/` : BOM et CPL | JLCPCB, rotations corrigées pour sa bibliothèque |
| `fab/seeed/` : BOM et CPL | Seeed Fusion, rotations de KiCad |
| [`docs/implantation.pdf`](docs/implantation.pdf) | Plan d'assemblage |

Le fabricant pose les 39 pièces. J3, J4 et R18 restent vides. Options : 2 couches, FR-4 de 1,6 mm, cuivre 1 oz, finition ENIG, perçage mini 0,3 mm.

Avant de payer, vérifier dans l'aperçu du fabricant : prise USB vers le bord, antenne de U1 vers la droite, broche 1 de U3, U4 et U5, sens de Q3, D2 et D3.

## Recharger le firmware en secours

1. **Câble USB**, cas normal.
2. **USB muet** : maintenir BOOT, appuyer sur RESET, relâcher BOOT. Le chargeur interne répond alors, même si le firmware est cassé.
3. **Prise USB abîmée** : souder J4 et brancher un adaptateur UART **3,3 V** sur GND, TX et RX. EN et BOOT y sont aussi. Alimenter par une seule source à la fois.

## Pièces à surveiller

Relevé du 1er janvier 2027 chez JLCPCB, pour 5 cartes : aucune rupture, environ 34 $ de pièces et 39 $ de frais de chargement, **hors circuits, pose, port et TVA**.

| Pièce | Stock | Conséquence |
|---|---|---|
| **U5 MICRF113** | 67 | À recontrôler juste avant la commande. Aucun remplaçant en stock ; un autre modèle imposerait de refaire les essais radio |
| C13, 1,8 pF | 636 | Suffisant, à recontrôler |

## Avant la commande

- **Aucune carte ne sera commandée** tant qu'un kit ESP32-C6 n'a pas réussi Thread et l'ouverture des deux portes.

## Régénérer

Demande KiCad 9 et ngspice. `scripts/circuit.py` est la source unique.

```bash
cd hardware/usb
python3 scripts/gen_footprints.py && python3 scripts/gen_schematic.py && python3 scripts/gen_docs.py
kicad-cli sch erc garage-gateway-usb.kicad_sch --severity-all --exit-code-violations -o /tmp/erc.rpt
python3 scripts/gen_pcb.py      # environ 1 min ; demande aussi numpy, numba, scipy et pillow
python3 scripts/fabrication.py && python3 scripts/gen_image.py
python3 antenne/simuler.py && python3 antenne/bilan.py   # antenne 2,4 GHz, environ 3 min
python3 sim/alimentation.py && python3 sim/check_sims.py
```

Résultat attendu : 0 erreur, 0 avertissement à l'ERC. Le DRC tolère un seul type d'avertissement : les dessins de J1 et de U1 dépassent le bord, c'est voulu.
