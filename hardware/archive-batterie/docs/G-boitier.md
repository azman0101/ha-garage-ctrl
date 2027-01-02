# G – Boîtier

> **Archive : carte B.1, sur batterie, à ne pas commander.** La carte suivie est la [Rev D](../../usb/README.md).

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
python3 hardware/archive-batterie/boitier/boitier.py     # écrit les STL et le STEP
python3 hardware/archive-batterie/boitier/verifier.py    # collisions, ouvertures, zones radio, batterie
```

`verifier.py` compare le boîtier au modèle 3D de la carte. U1, J1, SW1, SW2 et Y1 n'ont pas de modèle KiCad : ils sont remplacés par des volumes. Largeur possible : 43 mm au plus ; longueur : 54 mm. Jeu prévu autour : 1 mm de chaque côté et 1,5 mm au-dessus, car une LiPo gonfle en vieillissant.

## Imprimer et monter

- **PETG**, 4 périmètres et remplissage à 100 % : [pourquoi](#matériau-et-résistance).
- Impression dans l'orientation des fichiers, sans support. Le couvercle est à l'envers, face extérieure sur le plateau.
- 4 vis M2.5 × 8 et 4 écrous M2.5, **en nylon**. Les écrous se logent sous le plateau. Le plafond de leur logement s'imprime dans le vide autour du trou : repasser un foret de 2,8 mm si la vis force.
- **Couvercle clair** (blanc ou gris clair), sinon les LED ne se voient pas : [pourquoi](#led-à-travers-la-paroi).
- Ordre : écrous et carte sur le plateau, batterie dans le fond, **fiche dans J2 pendant que la carte est tenue au-dessus**, plateau dans le fond, couvercle. Une fois la carte en place, il n'y a plus la place pour les doigts.
- Caler la batterie avec un peu de mousse, sans la serrer.
- **Fermer en appuyant sur les bords, au-dessus des crochets, jamais au milieu** : un appui fort au milieu peut enfoncer BOOT et commander la porte 1.
- Le plastique reste à 5 mm ou plus du cuivre des antennes, sauf aux appuis du bord gauche et au poteau H1, qui tiennent la carte.
- Variante filaire : `TROU_FIL = 2.5` perce le couvercle au-dessus de J3.

## Simulations

Calculé et simulé, jamais mesuré. `montage.py`, `lumiere.py` et `resistance.py` refont tout et sont contrôlés en CI.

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

Seul un essai avec un vrai câble permettra de choisir la longueur : [gabarit à imprimer et protocole](../boitier/gabarit-fils/README.md). La poche des fils reste inchangée d'ici là.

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
- **Couvercle foncé : ajouter les deux guides.** `GUIDE=1 python3 hardware/archive-batterie/boitier/boitier.py` prépare le couvercle et les tiges.
- Un trou éblouit de face et disparaît de côté : il est plus profond que large.
- La LED de charge (2,9 mA) est environ deux fois plus lumineuse. Mêmes conclusions.

**Marge d'erreur : du pire au meilleur cas, un facteur 10 de face.** Elle vient surtout du plastique, dont l'opacité n'est pas publiée : les valeurs utilisées sont supposées. Autres hypothèses : LED de 67 à 195 mcd à 20 mA ([fiche du vendeur](https://www.lcsc.com/product-detail/C84256.html)), intensité proportionnelle au courant, 9 mm entre LED et paroi, seuil de l'œil d'Adrian (1989) pour une personne jeune. En plein soleil, la LED ne se verra pas.

Essai réel : `gabarit.stl` porte quatre fenêtres de 0,4, 0,6, 0,8 et 1 mm. Le tenir au-dessus de D2 allumée et garder la plus épaisse qui se voit bien.

### Matériau et résistance

**Retenu : PETG**, pour sa tenue entre couches et sa facilité d'impression.

| Fiches Prusament | PLA | **PETG** | ASA |
|---|---|---|---|
| Rigidité (module) | 2,3 à 2,4 GPa | 1,5 à 1,6 GPa | 1,6 à 1,7 GPa |
| Limite, à plat | 51 MPa | 47 MPa | 42 MPa |
| **Tenue entre couches** | 17 MPa | **18 MPa** | 11 MPa |
| Se déforme sous charge (0,45 MPa) à | **55 °C** | 68 °C | **93 °C** |
| Choc, éprouvette lisse | 13 kJ/m² | pas de rupture | 25 kJ/m² |
| Impression | Facile | Facile | Plateau à 110 °C, imprimante fermée, vapeurs à évacuer |
| Verdict | Non : trop sensible à la chaleur | **Oui**, à l'intérieur et à l'ombre | Seulement si le boîtier chauffe ou reçoit le soleil : crochets plus fragiles |

Sources : fiches [PLA](https://www.matterhackers.com/r/xFvGl8), [PETG](https://www.3dprintergear.com.au/assets/files/technical-data-sheet%20(1).pdf) et [ASA](https://storage.googleapis.com/prusa3d-content-prod-14e8-wordpress-prusament-prod/2024/05/86987011-tds_prusament-asa_2024_de.pdf) du fabricant, les deux premières copiées par des revendeurs. Une autre marque donnera d'autres valeurs.

**Résistance calculée** en 3D par éléments finis. La marge est le rapport entre la limite du plastique et la contrainte, à plat ou entre couches, selon le cas le plus défavorable. Il faut au moins 2. Contraintes lues en surface, là où elles sont les plus fortes.

| Effort, PETG / ASA | Référence | Galet | Bloc | Technique |
|---|---|---|---|---|
| Fermer ou ouvrir, paroi du fond | × 3,3 / **× 1,9** | × 3,3 / **× 1,9** | × 3,2 / **× 1,8** | × 3,0 / **× 1,7** |
| Fermer ou ouvrir, lèvre du couvercle | × 3,9 / × 2,3 | × 3,7 / × 2,1 | × 3,7 / × 2,1 | × 3,3 / **× 1,9** |
| Appuyer 30 N (3 kg) au milieu du couvercle | × 3,6 / × 3,2 | × 7,9 / × 7,0 | × 3,8 / × 3,4 | × 3,5 / × 3,1 |
| Appuyer sur BOOT | × 9,1 / × 7,6 | × 9,3 / × 7,8 | × 8,9 / × 7,5 | × 8,8 / × 7,4 |
| Pousser 40 N (4 kg) sur la prise USB : pied des poteaux | × 7,2 / × 4,4 | × 7,2 / × 4,4 | × 7,2 / × 4,4 | × 7,2 / × 4,4 |

**En PETG, les quatre formes tiennent** à tous ces efforts.

**Voir chaque essai.** Plus le bleu est foncé, plus le plastique approche de sa limite. Les déformations sont grossies pour être visibles, du même facteur pour les quatre boîtiers.

| Essai | Animation |
|---|---|
| [Fermer ou ouvrir : paroi du fond](../boitier/img/resistance-paroi.mp4) | [![Parois du fond écartées par les crochets](../boitier/img/resistance-paroi.jpg)](../boitier/img/resistance-paroi.mp4) |
| [Fermer ou ouvrir : lèvre du couvercle](../boitier/img/resistance-levre.mp4) | [![Lèvre du couvercle poussée par les crochets](../boitier/img/resistance-levre.jpg)](../boitier/img/resistance-levre.mp4) |
| [Appuyer au milieu du couvercle](../boitier/img/resistance-milieu.mp4) | [![Couvercles creusés par le pouce](../boitier/img/resistance-milieu.jpg)](../boitier/img/resistance-milieu.mp4) |
| [Appuyer sur BOOT](../boitier/img/resistance-boot.mp4) | [![Languette BOOT pliée](../boitier/img/resistance-boot.jpg)](../boitier/img/resistance-boot.mp4) |
| [Pousser sur la prise USB](../boitier/img/resistance-usb.mp4) | [![Plateau et poteaux de la carte sous la poussée](../boitier/img/resistance-usb.jpg)](../boitier/img/resistance-usb.mp4) |

Le plateau est la même pièce dans les quatre boîtiers, d'où une seule vue pour l'USB. Pour refaire les animations : `hardware/archive-batterie/boitier/resistance_animee.py`.

- **Les poteaux de la carte ont une collerette** de 9 mm de diamètre et 1,5 mm de haut : le logement d'écrou traverse le plateau, et c'est elle qui relie le poteau au reste. Près de la vis H1, elle est rognée pour rester à 5 mm du cuivre de l'antenne.
- **En ASA, ouvrir le boîtier rarement** : la marge des crochets passe sous 2.
- **Trois couvercles sont souples : référence, bloc et technique.** 30 N au milieu les creusent de 1,3 à 1,4 mm en PETG, contre 0,4 mm pour le galet. Le poussoir touche BOOT dès 12 N et le déclenche vers 90 N, soit la force de fermeture : appuyer sur les bords, jamais au milieu. Pour le galet : 37 N, puis plus de 200 N.
- **Rien ne force en permanence sur les crochets** : une fois le boîtier fermé, il reste 0,25 mm de jeu autour d'eux. Le plastique n'a donc pas de raison de se détendre à cet endroit.

**Limites du calcul :**

- Pièces supposées pleines, sans défaut, à température ambiante. Une impression creuse ou mal collée tient moins.
- Calcul linéaire : les 90 N et 200 N sont des ordres de grandeur.
- Un maillage plus fin change de moins de 10 % les marges des crochets et des poteaux.
- **Pas simulé** : chute, vieillissement, échauffement pendant la charge, gonflement de la batterie.

## Choisir la forme

Quatre formes, même intérieur, mêmes contrôles de collision, de radio et d'impression. **Conseillée : le galet.** Le boîtier de référence reste celui des fichiers décrits plus haut. **Aucune forme n'a été imprimée.**

| | Référence | **Galet (conseillé)** | Bloc | Technique |
|---|---|---|---|---|
| | ![Référence](../boitier/img/look-actuel.jpg) | ![Galet](../boitier/img/look-galet.jpg) | ![Bloc](../boitier/img/look-bloc.jpg) | ![Technique](../boitier/img/look-technique.jpg) |
| Dimensions | 114 × 74,5 × 28 mm | 118 × 74,5 × 29 mm | 114 × 74,5 × 28 mm | 114 × 75,3 × 28 mm |
| Plastique, 3 pièces pleines | 58 cm³ | 83 cm³ | 70 cm³ | 58 cm³ |
| Bosse de J2 | Visible | Cachée par la façade | Cachée par la façade | Visible |
| Teintes | Couvercle clair | Une seule, claire | Fond foncé, couvercle clair | Couvercle clair |
| Prise USB | Ouverture simple | Renfoncement pour les grosses fiches | Renfoncement | Ouverture simple |
| [Solidité en PETG](#matériau-et-résistance) | Suffisante, couvercle souple | Suffisante, couvercle rigide | Suffisante, couvercle souple | Suffisante, couvercle souple |
| À surveiller à l'impression | Rien de particulier | Pont de 16 mm au-dessus de l'USB | Pont de 16 mm au-dessus de l'USB | Rien de particulier |
| Patins de 10 mm | À coller sur le fond, plat | Quatre creux | Quatre creux | Quatre creux |
| À prendre si | Tu vas au plus simple | Il reste visible sur une étagère | Tu veux deux couleurs | Ton imprimante laisse des traces : nervures et rainures les cachent |

**Pourquoi le galet** : il se fait oublier, son couvercle clair laisse voir les LED et fléchit [trois fois moins](#matériau-et-résistance) que celui de la référence, et l'USB a un renfoncement. En contrepartie, il demande environ 40 % de plastique en plus. Son couvercle plus épais coûte un peu de lumière : 4,4 fois le seuil au pire pour la LED de statut, au lieu de 5,5.

**Fichiers prêts à imprimer :**

| Forme | Fond | Couvercle | Plateau | Pour modifier |
|---|---|---|---|---|
| Référence | [fond](../boitier/fond.stl) | [couvercle](../boitier/couvercle.stl) | [plateau](../boitier/plateau.stl) | [assemblage](../boitier/boitier.step) |
| **Galet** | [fond](../boitier/galet/fond.stl) | [couvercle](../boitier/galet/couvercle.stl) | [plateau](../boitier/galet/plateau.stl) | [assemblage](../boitier/galet/boitier.step) |
| Bloc | [fond](../boitier/bloc/fond.stl) | [couvercle](../boitier/bloc/couvercle.stl) | [plateau](../boitier/bloc/plateau.stl) | [assemblage](../boitier/bloc/boitier.step) |
| Technique | [fond](../boitier/technique/fond.stl) | [couvercle](../boitier/technique/couvercle.stl) | [plateau](../boitier/technique/plateau.stl) | [assemblage](../boitier/technique/boitier.step) |

Vues du galet : [façade avec câble](../boitier/img/galet-face.jpg), [dessous avec patins](../boitier/img/galet-dessous.jpg). Après un changement de `boitier.py`, régénérer chaque forme : `FORME=bloc python3 hardware/archive-batterie/boitier/boitier.py`.

## Mode d'emploi

Le même pour les quatre formes, sauf les points signalés dans le tableau. En vidéo : [`boitier.mp4`](../../../docs/archive-batterie/media/boitier.mp4), avec la voix off.

1. **Essayer** : imprimer `gabarit.stl` et y poser la carte réelle. Contrôler les trous, la prise USB et les LED. Essayer les fils avec le [gabarit des fils](../boitier/gabarit-fils/README.md).
2. **Imprimer** les trois pièces [sans support](#imprimer-et-monter). Galet et bloc : ventilation forte au-dessus de l'USB.
3. **Monter** dans l'ordre : carte vissée sur le plateau, batterie dans le fond, polarité contrôlée au multimètre, fiche dans J2, carte, couvercle. Appuyer sur les bords.
4. **Coller quatre patins** adhésifs de 10 mm de diamètre et 2 à 3 mm d'épaisseur.
5. **Utiliser** : la languette du couvercle est le [bouton BOOT](../../../docs/utilisation/README.md#le-bouton-boot), le petit trou est RESET. La batterie se recharge boîtier fermé.
6. **Ouvrir** : débrancher l'USB. Glisser une lame plate dans l'encoche d'un petit côté, soulever, recommencer de l'autre côté, puis retirer le couvercle bien droit. L'ouverture a été contrôlée sans collision pour les quatre formes (`ouverture.py`).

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
- PETG ; ASA si le boîtier chauffe ; pas de PLA : [comparaison](#matériau-et-résistance).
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

Modèle 3D de la carte, à refaire si elle change : `kicad-cli pcb export step --subst-models --no-dnp -f -o hardware/archive-batterie/boitier/carte.step hardware/archive-batterie/garage-gateway.kicad_pcb` (paquet `kicad-packages3d` nécessaire).

## Vérifications

1. Imprimer d'abord `gabarit.stl`.
2. Y poser la carte assemblée, câble USB et batterie branchés.
3. Imprimer le boîtier complet, puis refaire les [mesures radio](../../docs/F-mesures-prototype.md#radio-43392-mhz) boîtier fermé.
