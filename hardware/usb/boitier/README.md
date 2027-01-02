# Boîtier de la Rev D

**115 × 65 × 16,6 mm, deux pièces clipsées, sans vis.** L'ancien boîtier sur batterie faisait 28 mm d'épaisseur. Conçu et contrôlé par calcul : **rien n'est encore imprimé.**

![Boîtier fermé, câble USB branché](img/ferme.jpg)

| Ouvert | Éclaté | Dos |
|---|---|---|
| ![Fond avec la carte](img/ouvert.jpg) | ![Fond, carte et couvercle](img/eclate.jpg) | ![Deux trous de serrure pour le mur](img/dos.jpg) |

## Choix

| Choix | Raison |
|---|---|
| Quatre pattes longues dans le couvercle | Elles plient pour fermer. Deux encoches aux bouts du boîtier permettent de l'ouvrir avec une lame |
| La carte est prise entre le fond et le couvercle | Des butées reprennent l'effort quand on branche le câble |
| Plastique à 5 mm au moins du cuivre des antennes | Le plastique décale leur fréquence. Exception : deux appuis tiennent le bord gauche à 0,5 mm du cuivre 433 MHz |
| Languette BOOT, trou RESET de 2,2 mm | BOOT commande une porte et s'appuie au doigt ; RESET demande un trombone |
| Paroi de 0,6 mm sur la LED | La lumière traverse un couvercle clair, sans trou |
| Fentes sur les deux grands côtés | L'air circule, boîtier au mur comme sur une table |
| Deux trous de serrure, entraxe 30 mm | Vis loin des deux antennes et séparées de la carte par une cloison. Câble vers le bas |

Antenne filaire : mettre `TROU_FIL = 2.5` dans `boitier.py`, puis le relancer.

## Imprimer et monter

1. Imprimer d'abord **`gabarit.stl`** : la carte doit se poser sur les quatre pions et le câble doit passer. Tenir ses quatre fenêtres à 5 mm de la LED allumée : elles font 0,4, 0,6, 0,8 et 1 mm d'épaisseur. Reporter la meilleure dans `FENETRE`.
2. Imprimer `fond.stl` et `couvercle.stl` en **PETG**, couvercle clair, couches de 0,2 mm, sans support, dans le sens du fichier. Le PLA et l'ASA n'ont pas assez de marge aux pattes.
3. Au mur : deux vis de 4 mm, tête de 8 mm au plus et de 3 mm de haut, écartées de 30 mm.
4. Poser la carte dans le fond, puis presser le couvercle jusqu'aux quatre clics.

Éviter une plaque de métal ou un mur en béton armé juste derrière : les deux antennes y perdraient de la portée.

## Contrôles

```bash
pip install cadquery==2.8.0 numpy==2.5.3 gmsh==5.0.0 scikit-fem==13.1.0 scipy==1.18.1 pypardiso==0.4.7
python3 hardware/usb/boitier/boitier.py && python3 hardware/usb/boitier/verifier.py
for c in temoin crochets couvercle prise mur; do python3 hardware/usb/boitier/resistance.py $c; done
```

`verifier.py` contrôle les collisions, le montage, les ouvertures, les distances aux antennes et l'impression sans support. `resistance.py` calcule les efforts ; la marge demandée est de 2 en PETG :

| Effort | Marge calculée |
|---|---|
| Pattes, à la fermeture | × 2,4 |
| 30 N au milieu du couvercle, qui se creuse de 1,3 mm | × 3,0 |
| Languette BOOT, 2 N pour appuyer | × 8,8 |
| 40 N pour brancher ou débrancher le câble | × 7,5 |
| 20 N sur une seule vis murale | × 2,5 |

**Limites :** matière supposée régulière ; une vraie impression varie, surtout entre les couches. L'usure des pattes, la chaleur et la tenue de la prise soudée ne sont pas calculées. Effet du boîtier sur l'antenne Thread et Wi-Fi : [0,4 dB simulé](../README.md#antenne-thread-et-wi-fi).

Après une modification de la carte : `kicad-cli pcb export step --subst-models --no-dnp -f -o carte.step ../garage-gateway-usb.kicad_pcb`.
