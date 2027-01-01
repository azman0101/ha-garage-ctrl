# G – Boîtier

**État :** modèle 3D dessiné et contrôlé par calcul. **Jamais imprimé, rien n'est mesuré.** Batterie prévue : LiPo protégée de 35 × 53 × 6,5 mm.

![Vue éclatée](../boitier/img/eclate.jpg)

| Pièce | Fichier | Rôle |
|---|---|---|
| Fond | [`fond.stl`](../boitier/fond.stl) | Batterie, ouverture USB, appuis au bord gauche |
| Plateau | [`plateau.stl`](../boitier/plateau.stl) | Porte la carte avec 4 vis et l'isole de la batterie |
| Couvercle | [`couvercle.stl`](../boitier/couvercle.stl) | S'emboîte. Languette BOOT, trou RESET, LED, aération |
| Gabarit | [`gabarit.stl`](../boitier/gabarit.stl) | À imprimer d'abord, pour contrôler la carte réelle et la visibilité des LED |
| Guide de lumière ×2 | [`guide.stl`](../boitier/guide.stl) | Seulement avec un couvercle foncé. En PETG naturel |

114 × 74,5 × 28 mm fermé. Tout l'assemblage : [`boitier.step`](../boitier/boitier.step). Autres vues : [fermé](../boitier/img/ferme.jpg), [ouvert](../boitier/img/ouvert.jpg), [coupe USB](../boitier/img/coupe-usb.jpg), [coupe batterie](../boitier/img/coupe-batterie.jpg), [dessous du couvercle](../boitier/img/dessous-couvercle.jpg).

## Adapter à la batterie

LiPo protégée d'environ 1000 mAh, **35 × 53 × 6,5 mm au plus**, circuit compris. **Longueur de fil : pas encore validée** ([pourquoi](#fils-de-batterie)). Le calcul donne environ 75 mm au minimum pour brancher la fiche. Exemple, à contrôler à la réception : [PR523450](https://www.gotronic.fr/art-accu-lipo-3-7-vcc-1000-mah-pr523450-5813.htm), 34,5 × 52,5 × 6,2 mm, câble d'environ 100 mm, fiche JST-PH. Sa polarité n'est pas indiquée : la contrôler au multimètre.

Pour une autre taille, changer `BATTERIE` en haut de [`boitier.py`](../boitier/boitier.py), puis :

```bash
pip install cadquery==2.8.0
python3 hardware/boitier/boitier.py     # écrit les STL et le STEP
python3 hardware/boitier/verifier.py    # collisions, ouvertures, zones radio, batterie
```

`verifier.py` compare le boîtier au modèle 3D de la carte. U1, J1, SW1, SW2 et Y1 n'ont pas de modèle KiCad : ils sont remplacés par des volumes. Largeur possible : 43 mm au plus ; longueur : 54 mm.

## Imprimer et monter

- Impression dans l'orientation des fichiers, sans support. Le couvercle est à l'envers, face extérieure sur le plateau.
- 4 vis M2.5 × 8 et 4 écrous M2.5, **en nylon**. Les écrous se logent sous le plateau.
- **Couvercle clair** (blanc ou gris clair), sinon les LED ne se voient pas : [pourquoi](#led-à-travers-la-paroi).
- Ordre : écrous et carte sur le plateau, batterie dans le fond, **fiche dans J2 pendant que la carte est tenue au-dessus**, plateau dans le fond, couvercle. Une fois la carte en place, il n'y a plus la place pour les doigts.
- Caler la batterie avec un peu de mousse, sans la serrer.
- Le plastique reste à 5 mm ou plus du cuivre des antennes, sauf aux appuis du bord gauche et au poteau H1, qui tiennent la carte.
- Variante filaire : `TROU_FIL = 2.5` perce le couvercle au-dessus de J3.

## Simulations

Calculé et simulé, jamais mesuré. `montage.py` et `lumiere.py` refont tout et sont contrôlés en CI.

### Montage

![Batterie branchée, carte tenue au-dessus du fond](../boitier/img/montage.jpg)

**[Film du montage, 20 s](../boitier/img/montage.mp4)**. Il montre l'ordre des gestes et le mouvement des pièces rigides. **Les fils y sont dessinés à titre d'illustration** : ils traversent parfois une paroi et semblent raccourcir.

| Question | Résultat |
|---|---|
| Les pièces rigides se touchent-elles en descendant ? | Non : batterie, carte, fiche et couvercle, sur 45 mm. Fils non compris |
| Longueur des fils, courbure, pincement | **Non démontré**, voir ci-dessous |
| Polarité | **Rouge (+) à gauche**, côté USB vers soi |
| Force pour fermer | 70 à 100 N à deux mains (environ 10 kg), 33 N au plus par crochet |
| Déformation des crochets | 0,3 %, pour une limite de 2 % : le boîtier se rouvre |
| Ouvrir | Lame plate dans une encoche, un petit côté puis l'autre |
| Appui sur BOOT | 2 à 3,5 N, languette déformée de 0,4 % |

#### Fils de batterie

Rien ne garantit encore que les fils se rangent sans être pincés ni tirés, quelle que soit leur longueur.

- **Calculé** : il faut environ 75 mm pour brancher la fiche avec la carte tenue 40 mm au-dessus du fond. C'est un trajet sans marge, pas une longueur conseillée.
- **Simulé, portée limitée** : un seul fil, au repos, trouve une forme possible dans la poche. Le contact avec les pièces n'est contrôlé que pour 75 mm, carte déjà en place.
- **Pas contrôlé** : les deux fils ensemble, leur mouvement pendant la descente de la carte, la fermeture et l'ouverture, ni l'effort sur la fiche et la batterie.
- Le rayon de 3,9 mm (3 fois le diamètre) est une hypothèse, à comparer au câble acheté.

Seul un essai avec un vrai câble permettra de choisir la longueur : [gabarit à imprimer et protocole](../boitier/gabarit-fils/README.md). Le boîtier reste inchangé d'ici là.

Hypothèses des efforts : PETG imprimé de 1500 à 2100 MPa, frottement de 0,3, parois parfaites. La force réelle peut facilement varier du simple au double.

### LED à travers la paroi

Combien de fois la lumière dépasse-t-elle le seuil de l'œil, à 1 m ? Sous 3, on risque de ne pas la voir. **Pire cas** : LED la plus faible, plastique le plus opaque.

| LED de statut (1,5 mA) | Dans le noir | 100 lux, de face / à 45° | 500 lux, de face / à 45° |
|---|---|---|---|
| **Clair, paroi de 0,6 mm (retenu)** | plus de 600 | 32 / 23 | **7,6 / 5,5** |
| Clair, paroi de 0,4 à 1 mm | plus de 500 | 18 à 55 / 18 à 25 | 4,3 à 13 / 4,2 à 5,9 |
| Foncé, paroi de 0,4 mm | 157, mais 0,9 à 45° | 14 / 0,1 | 4,1 / 0 |
| Foncé, paroi de 0,6 mm | 13, mais 0,1 à 45° | 1,2 / 0 | 0,4 / 0 |
| Foncé, guide de lumière | plus de 900 | 90 / 88 | 26 / 25 |
| Trou de 3 mm | très visible | très visible / **invisible** | très visible / **invisible** |

- **Couvercle clair : la paroi actuelle suffit**, de face comme de côté. Contraste avec le couvercle, de face : 0,5 à 5,6 à 100 lux, 0,1 à 1,1 à 500 lux.
- **Couvercle foncé : ajouter les deux guides.** `GUIDE=1 python3 hardware/boitier/boitier.py` prépare le couvercle et les tiges.
- Un trou éblouit de face et disparaît de côté : il est plus profond que large.
- La LED de charge (2,9 mA) est environ deux fois plus lumineuse. Mêmes conclusions.

**Marge d'erreur : du pire au meilleur cas, un facteur 10 de face.** Elle vient surtout du plastique, dont l'opacité n'est pas publiée : les valeurs utilisées sont supposées. Autres hypothèses : LED de 67 à 195 mcd à 20 mA ([fiche du vendeur](https://www.lcsc.com/product-detail/C84256.html)), intensité proportionnelle au courant, 9 mm entre LED et paroi, seuil de l'œil d'Adrian (1989) pour une personne jeune. En plein soleil, la LED ne se verra pas.

Essai réel : `gabarit.stl` porte quatre fenêtres de 0,4, 0,6, 0,8 et 1 mm. Le tenir au-dessus de D2 allumée et garder la plus épaisse qui se voit bien.

## Trois allures

Même intérieur, mêmes contrôles, même angle de vue. **Le boîtier actuel reste la référence** tant qu'aucune allure n'est choisie.

| Galet doux **(recommandé)** | Bloc net | Technique texturé |
|---|---|---|
| ![Galet](../boitier/img/look-galet.jpg) | ![Bloc](../boitier/img/look-bloc.jpg) | ![Technique](../boitier/img/look-technique.jpg) |
| 118 × 74,5 × 29 mm | 114 × 74,5 × 28 mm | 114 × 75,3 × 28 mm |
| La bosse de J2 disparaît dans la façade | La bosse disparaît aussi | La bosse reste visible |
| Une seule teinte claire | Deux teintes, joint creux | Nervures et rainures, qui cachent les défauts d'impression |

**Pourquoi le galet** : il se fait oublier sur une étagère, son couvercle clair laisse voir les LED, ses bords adoucis s'impriment bien, et l'USB a un renfoncement pour les grosses fiches. En contrepartie, il demande environ 40 % de plastique en plus.

Il est entièrement modélisé, dans [`boitier/galet/`](../boitier/galet) : [fond](../boitier/galet/fond.stl), [couvercle](../boitier/galet/couvercle.stl), [plateau](../boitier/galet/plateau.stl), [assemblage](../boitier/galet/boitier.step). Vues : [façade avec câble](../boitier/img/galet-face.jpg), [dessous avec patins](../boitier/img/galet-dessous.jpg).

- Impression sans support : pentes de 45° au plus, ponts de 10 mm au plus.
- **Quatre patins adhésifs** de 10 mm de diamètre et 2 à 3 mm d'épaisseur, dans les creux du dessous.
- Son couvercle plus épais coûte un peu de lumière : 4,4 fois le seuil au pire pour la LED de statut, au lieu de 5,5.
- Montage, fils et efforts : mêmes résultats que plus haut.

`FORME=galet`, `bloc` ou `technique` devant `boitier.py`, `verifier.py` ou `montage.py` choisit l'allure. Aucune n'a été imprimée.

## Cahier des charges

Positions tirées de `garage-gateway.kicad_pcb` : origine en haut à gauche, face composants vers soi, antenne 433 MHz à gauche, en mm. À contrôler sur une carte réelle avant impression définitive.

### Carte

| Élément | Position (x ; y) | Besoin |
|---|---|---|
| Carte | 100 × 50 × 1,6 | Jeu de 0,5 mm par côté |
| Trous de fixation ⌀ 2,7 (M2.5) | 42 ; 4,2 – 55,4 ; 36,4 – 97 ; 3,4 – 97 ; 46,6 | Plots, vis nylon |
| USB-C (J1) | 83,05, bord bas | Ouverture d'environ 13 × 7 mm : la prise arrive au ras de la carte, la paroi doit laisser passer le corps du câble |
| Batterie (J2) | 61,6, bord bas | Environ 15 mm libres devant, pour la fiche et le pli des fils |
| BOOT (SW2) / RESET (SW1) | 79,2 ; 4,4 / 87,5 ; 4,4 | BOOT accessible, avec languette ou poussoir ; RESET par un petit trou. Hauteur à mesurer |
| LED charge (D1) / statut (D2) | 70,4 ; 47,4 / 73,8 ; 26,6 | Paroi de 0,6 mm, couvercle clair |
| J4 (non monté) | 42 à 54,7 ; 46,5 | Rien, sauf débogage |

Hauteur libre au-dessus de la carte : 8 mm, à confirmer sur la carte assemblée. Aucun trou de fixation du côté de l'antenne 433 MHz : prévoir un appui simple au bord gauche, sans vis.

### Zones radio

| Zone | Règle |
|---|---|
| x < 38 (antenne 433 MHz) | Ni batterie, ni fil, ni vis, ni métal, **dessus comme dessous** |
| x > 93 (antenne Thread) | Idem ; vis nylon obligatoires |
| Parois près des antennes | Plastique sans carbone ni métal, à 5 mm ou plus du cuivre si possible |

### Batterie

- Sous la carte, entre x = 45 et x = 90, dans un logement séparé des soudures par une cloison ou un isolant.
- Éviter les plots de fixation et laisser du jeu : une LiPo gonfle en vieillissant. Ne jamais la serrer.
- Choisir la batterie **avant** d'imprimer : ses dimensions fixent l'épaisseur du boîtier.
- Quelques fentes d'aération près de U2 (x = 70 ; y = 39), qui chauffe pendant la charge.

### Usage

- Pose à l'intérieur, à l'abri de la pluie et du soleil, loin des grandes surfaces métalliques.
- PETG ou ASA plutôt que PLA, qui se déforme à la chaleur.
- Accorder l'antenne **dans le boîtier fermé** : le plastique et la batterie décalent la fréquence.
- Variante avec antenne filaire : prévoir 17,3 cm de fil droit depuis J3 (52,5 ; 17,9), dans le boîtier ou par un trou.

## Vidéos

<!-- videos:boitier:debut (généré, modifier docs/training/videos.yaml) -->

**Vidéos**

- [Simple Electronic Enclosure in FreeCAD](https://www.youtube.com/watch?v=A5-FEQfUw44) (CAD CAM Lessons, EN, 13:01) : fond et couvercle
- [3D Model Perfect PCB Project Boxes in Minutes!](https://www.youtube.com/watch?v=7ax-VmkeHrE&t=87s) (Garage Tinkering, EN, 30:09) : Fusion, à partir du modèle 3D de la carte
- [3d Printing PETG For Beginners! Great For Functional Parts](https://www.youtube.com/watch?v=TEAD8yKPEkc&t=514s) (ModBot, EN, 16:36) : PETG
- [Pourquoi et comment imprimer de l'ASA ?](https://www.youtube.com/watch?v=HpgkXJZ2MtI&t=602s) (Polyfab3D, FR, 26:33) : ASA

*Vidéos non visionnées. Transcription lue : 4 sur 4. Les autres passages viennent des chapitres YouTube.*

<!-- videos:boitier:fin -->

Modèle 3D de la carte, à refaire si elle change : `kicad-cli pcb export step --subst-models --no-dnp -f -o hardware/boitier/carte.step hardware/garage-gateway.kicad_pcb` (paquet `kicad-packages3d` nécessaire).

## Vérifications

1. Imprimer d'abord `gabarit.stl`.
2. Y poser la carte assemblée, câble USB et batterie branchés.
3. Imprimer le boîtier complet, puis refaire les [mesures radio](F-mesures-prototype.md#radio-43392-mhz) boîtier fermé.
