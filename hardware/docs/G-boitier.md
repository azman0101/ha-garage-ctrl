# G – Boîtier (cahier des charges)

**Aucun modèle 3D n'existe encore.** Positions tirées de `garage-gateway.kicad_pcb` : origine en haut à gauche, face composants vers soi, antenne 433 MHz à gauche, en mm. À contrôler sur une carte réelle avant impression définitive.

## Carte

| Élément | Position (x ; y) | Besoin |
|---|---|---|
| Carte | 100 × 50 × 1,6 | Jeu de 0,5 mm par côté |
| Trous de fixation ⌀ 2,7 (M2.5) | 42 ; 4,2 – 55,4 ; 36,4 – 97 ; 3,4 – 97 ; 46,6 | Plots, vis nylon |
| USB-C (J1) | 83,05, bord bas | Ouverture d'environ 13 × 7 mm : la prise arrive au ras de la carte, la paroi doit laisser passer le corps du câble |
| Batterie (J2) | 61,6, bord bas | Environ 15 mm libres devant, pour la fiche et le pli des fils |
| BOOT (SW2) / RESET (SW1) | 79,2 ; 4,4 / 87,5 ; 4,4 | BOOT accessible, avec languette ou poussoir ; RESET par un petit trou. Hauteur à mesurer |
| LED charge (D1) / statut (D2) | 70,4 ; 47,4 / 73,8 ; 26,6 | Trou ou paroi fine translucide |
| J4 (non monté) | 42 à 54,7 ; 46,5 | Rien, sauf débogage |

Hauteur libre au-dessus de la carte : 8 mm, à confirmer sur la carte assemblée. Aucun trou de fixation du côté de l'antenne 433 MHz : prévoir un appui simple au bord gauche, sans vis.

## Zones radio

| Zone | Règle |
|---|---|
| x < 38 (antenne 433 MHz) | Ni batterie, ni fil, ni vis, ni métal, **dessus comme dessous** |
| x > 93 (antenne Thread) | Idem ; vis nylon obligatoires |
| Parois près des antennes | Plastique sans carbone ni métal, à 5 mm ou plus du cuivre si possible |

## Batterie

- Sous la carte, entre x = 45 et x = 90, dans un logement séparé des soudures par une cloison ou un isolant.
- Éviter les plots de fixation et laisser du jeu : une LiPo gonfle en vieillissant. Ne jamais la serrer.
- Choisir la batterie **avant** de dessiner : ses dimensions fixent l'épaisseur du boîtier.
- Quelques fentes d'aération près de U2 (x = 70 ; y = 39), qui chauffe pendant la charge.

## Usage

- Pose à l'intérieur, à l'abri de la pluie et du soleil, loin des grandes surfaces métalliques.
- PETG ou ASA plutôt que PLA, qui se déforme à la chaleur.
- Accorder l'antenne **dans le boîtier fermé** : le plastique et la batterie décalent la fréquence.
- Variante avec antenne filaire : prévoir 17,3 cm de fil droit depuis J3 (52,5 ; 17,9), dans le boîtier ou par un trou.

## Vidéos

<!-- videos:boitier:debut (généré, modifier docs/training/videos.yaml) -->

**Vidéos**

- [Simple Electronic Enclosure in FreeCAD](https://www.youtube.com/watch?v=A5-FEQfUw44) (CAD CAM Lessons, EN, 13:01) : fond et couvercle
- [3D Model Perfect PCB Project Boxes in Minutes!](https://www.youtube.com/watch?v=7ax-VmkeHrE&t=43s) (Garage Tinkering, EN, 30:09) : Fusion, à partir du modèle 3D de la carte
- [3d Printing PETG For Beginners! Great For Functional Parts](https://www.youtube.com/watch?v=TEAD8yKPEkc&t=668s) (ModBot, EN, 16:36) : PETG
- [Pourquoi et comment imprimer de l'ASA ?](https://www.youtube.com/watch?v=HpgkXJZ2MtI&t=560s) (Polyfab3D, FR, 26:33) : ASA

*Vidéos non visionnées. Transcription lue : 0 sur 4. Les autres passages viennent des chapitres YouTube.*

<!-- videos:boitier:fin -->

Modèle 3D de la carte à importer : `kicad-cli pcb export step --subst-models -o carte.step hardware/garage-gateway.kicad_pcb`. Les composants n'y figurent que si les modèles 3D de KiCad sont installés.

## Vérifications

1. Imprimer d'abord une plaque avec les 4 trous et la découpe USB-C.
2. Y poser la carte assemblée, câble USB et batterie branchés.
3. Imprimer le boîtier complet, puis refaire les [mesures radio](F-mesures-prototype.md#radio-43392-mhz) boîtier fermé.
