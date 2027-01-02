# Liste d'achats

Pour la **passerelle alimentée par USB**, avec un ESP32-C6 posé en usine. Point de départ : des tournevis et [un fer à souder](#ton-fer-à-souder--à-garder). Livraison en France, prix TTC en euros.

**Prix relevés les 1er et 2 janvier 2027** sur la page du vendeur. « À vérifier » : page illisible ou prix non trouvé, donc **hors des totaux**. Rien n'est commandé, ni essayé.

| Panier | Quand | Total vérifié | Reste à chiffrer |
|---|---|---|---|
| [1. Maintenant](#panier-1--maintenant) | Kit ESP32-C6, essais 1 à 5 | **237,85 €**, port compris | Rien |
| [2. À la commande des cartes](#panier-2--à-la-commande-des-cartes) | Contrôler la première carte, la mettre en boîte | **68,40 €**, port compris, **provisoire** | Visserie du boîtier |
| [3. Facultatif, ou à emprunter](#panier-3--facultatif-ou-à-emprunter) | Matériel cher, peu utilisé | **85,40 €** si tout est acheté, sans le port | NanoVNA |

La carte arrive **déjà soudée**. Il ne reste à souder que l'antenne du montage d'essai : un seul fil, pas de petite pièce. Seuls deux secours, si l'antenne imprimée ou l'USB déçoivent, demanderaient une autre soudure ([panier 3](#panier-3--facultatif-ou-à-emprunter)).

Presque tout vient de **GoTronic** (France) : port 5,90 € en point relais, offert dès 120 €. Le multimètre vient de **Jeulin** (France) : port 12,50 €.

## Panier 1 : maintenant

| Article retenu | Pourquoi | Autre choix | Sert à | Qté | Prix | Total |
|---|---|---|---|---|---|---|
| **Sécurité** | | | | | | |
| [Lunettes 48036](https://www.gotronic.fr/art-lunettes-de-securite-48036.htm) | EN166, se portent sur des lunettes de vue | [48035](https://www.gotronic.fr/art-lunettes-de-securite-48035.htm), 2,50 € | Yeux : flux, pattes coupées | 1 | 2,90 | 2,90 |
| [Tapis silicone AS19](https://www.gotronic.fr/art-tapis-de-soudage-en-silicone-as19-32463.htm), 35 × 25 cm | Annoncé pour 500 °C et antistatique | AS11, 45 × 30 cm, 18,50 € | Protéger la table du fer chaud | 1 | 9,90 | 9,90 |
| **Souder l'antenne** | | | | | | |
| [Étain sans plomb ESP002](https://www.gotronic.fr/art-soudure-esp002-50-28648.htm), 0,5 mm, 50 g | Contient déjà son flux, restes sans danger pour la carte d'après le vendeur. 50 g suffisent largement | 100 g, 19,50 € | [Essai 1](../essais/1-montage.md#matériel) | 1 | 9,95 | 9,95 |
| [Troisième main PCH4](https://www.gotronic.fr/art-support-articule-pch4-7122.htm), avec loupe de 60 mm | Tient l'émetteur et le fil pendant la soudure, et sert à la contrôler | SBLR1ECO, 11,90 €, sans loupe | [Essai 1](../essais/1-montage.md#matériel) | 1 | 6,50 | 6,50 |
| [Pince HT318B](https://www.gotronic.fr/art-pince-a-denuder-ht318b-7108.htm) | Dénude dès 0,2 mm², la taille du fil d'antenne, et le coupe | Un cutter et une vieille pince coupante | [Essai 1](../essais/1-montage.md#matériel) | 1 | 17,40 | 17,40 |
| **Essais** | | | | | | |
| [ESP32-C6-DevKitC-1-N8](https://www.gotronic.fr/art-carte-esp32-c6-devkitc-1-n8-37657.htm) | Kit officiel d'Espressif. **Même module que la future carte** : ESP32-C6-WROOM-1-N8 | ESP32-C6-DevKitM-1-N4, 13,50 € : même puce, autre module, 4 Mo | [Essais 1 à 5](../essais/README.md) | 1 | 14,50 | 14,50 |
| [Kit 433 MHz TXRX433](https://www.gotronic.fr/art-kit-emetteur-recepteur-433-mhz-txrx433-36883.htm) | Émetteur MX-FS-03V, du type FS1000A, **433,92 MHz**. Un de réserve. Le récepteur ne sert pas | FS1000A seul, prix à vérifier. Ni 315 ni 868 MHz | [Essais 1 à 5](../essais/README.md) | 2 | 2,60 | 5,20 |
| [Fil rigide MD500N](https://www.gotronic.fr/art-fil-de-cablage-md500n-257.htm), 1 m | Reste droit : antenne de 17,3 cm, à souder. | Un fil de cuivre rigide récupéré | [Essai 1](../essais/1-montage.md#matériel) | 1 | 0,30 | 0,30 |
| [10 fils femelle-femelle BBJ15](https://www.gotronic.fr/art-pack-de-10-cables-de-connexion-f-f-bbj15-24396.htm), 15 cm | 3 pour l'émetteur, 2 pour mesurer sans toucher les broches voisines | BBJ5, 23 cm, 1,95 € | [Essai 1](../essais/1-montage.md#étapes) | 1 | 1,50 | 1,50 |
| [Câble USB-C vers USB-C](https://www.gotronic.fr/art-cordon-1-m-usbcc-1-34550.htm), 1 m | **Avec données** (480 Mb/s annoncés), direct sur un MacBook | Un câble que tu as, s'il transporte les données | [Essai 1](../essais/1-montage.md#matériel), puis programmer la carte | 1 | 4,90 | 4,90 |
| [Alimentation USB-C 5 V 3 A](https://www.gotronic.fr/art-alimentation-usb-type-c-30732.htm), Raspberry Pi officielle | Faite pour rester branchée, protégée contre les courts-circuits. Resservira pour la carte définitive | Un chargeur USB 5 V de marque que tu as déjà | Essais [2](../essais/2-thread.md#matériel) et [5](../essais/5-portes.md#matériel), à l'emplacement prévu | 1 | 12,50 | 12,50 |
| Routeur de bordure Thread | Déjà chez toi. Relie la carte à Home Assistant | Home Assistant Connect ZBT-2 | [Essai 2](../essais/2-thread.md#matériel), puis l'usage normal | 1 | 0,00 | 0,00 |
| Flipper Zero | Déjà chez toi. Lit le message envoyé, sans ouvrir la porte | À emprunter | [Essai 3](../essais/3-flipper.md#matériel) | 1 | 0,00 | 0,00 |
| bladeRF x40 et antenne 433 MHz | Déjà chez toi. Mesure les durées du signal | À emprunter | [Essai 4](../essais/4-bladerf.md#matériel) | 1 | 0,00 | 0,00 |
| Une deuxième personne | Surveille la porte pendant l'essai. **Obligatoire**, rien à acheter | Reporter l'essai | [Essai 5](../essais/5-portes.md#matériel) | 1 | 0,00 | 0,00 |
| Télécommandes et notices des moteurs | Déjà chez toi | Notice en ligne | [Essai 5](../essais/5-portes.md#matériel) | 1 | 0,00 | 0,00 |
| **Mesurer** | | | | | | |
| [Multimètre OWON XDM1041](https://jeulin.com/polytech_en/297338.html) (Jeulin) | Lu en direct par le Mac : [comparaison](#multimètre-relié-au-macbook) | [Elektor](https://www.elektor.fr/products/owon-xdm1041-true-rms-multimeter), 93,60 €, port à vérifier | [Essai 1](../essais/1-montage.md#étapes), puis toutes les mesures | 1 | 126,00 | 126,00 |
| [Hub USB-C vers USB-A](https://www.gotronic.fr/art-hub-usb-c-----4-usb-a-49840.htm) | Un MacBook récent n'a pas de prise USB-A, celle supposée du câble du multimètre | Un adaptateur que tu as déjà | [Lire le multimètre](../../outils/mesures/README.md) | 1 | 7,90 | 7,90 |
| **Port** | | | | | | |
| GoTronic | Point relais, sous 120 € d'achats | | | 1 | 5,90 | 5,90 |
| Jeulin | Livraison sous 8 jours | | | 1 | 12,50 | 12,50 |

**Total du panier 1 : 237,85 €**

- **Kit ESP32-C6** : le [carnet d'essais](../essais/README.md) et le firmware visent encore l'ancien kit ESP32-H2. Leur version ESP32-C6 est en préparation. Le kit est le bon : le [schéma de la carte USB](https://github.com/azman0101/ha-garage-ctrl/pull/47) utilise le même module. **Le commander est possible ; ne rien brancher** avant cette version du carnet, qui donnera les broches.
- **Ne plus acheter le kit ESP32-H2-DevKitM-1.**
- **Déjà chez toi** : ordinateur, téléphone (chronomètre, photos de près), règle, cutter.

### Soudure sans plomb

Dans l'Union européenne, l'étain contenant 0,3 % de plomb ou plus **ne peut pas être vendu au grand public**, depuis le 1er mars 2018. Textes officiels lus : [REACH, annexe XVII, entrée 30](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:02006R1907-20231201) (interdiction) et [règlement 2016/1179](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32016R1179) (plomb classé, seuil et date). L'étain classique en contient environ 40 %. Le sans-plomb fond vers 227 °C : régler le fer vers 350 °C.

**Fumées** : elles viennent du flux. Fenêtre ouverte, petit ventilateur sur le côté, visage jamais au-dessus. Se laver les mains.

### Ton fer à souder : à garder

Le **HOTO SNAPBLOQ I-A06** convient. Aucun fer, aucune panne ni aucun support à acheter. D'après [le fabricant](https://hototools.com/products/snapbloq-a06-cordless-soldering-iron) et les fiches des vendeurs, sans essai de ma part : 93 à 449 °C, 60 W sur batterie, 3 pannes C245, support et éponge fournis.

- Panne **C245-C2** (biseau), 350 °C.
- Il n'a pas de mise à la terre : **souder sur batterie, câble USB-C débranché**, et l'émetteur non relié.
- S'exercer d'abord sur deux bouts de fil.

## Panier 2 : à la commande des cartes

**Ne rien commander ici pour l'instant.** Le [schéma de la carte USB](https://github.com/azman0101/ha-garage-ctrl/pull/47) existe, mais pas encore la carte ni son boîtier : cette liste peut changer. Attendre aussi la réussite des essais 1 à 5.

| Article retenu | Pourquoi | Autre choix | Sert à | Qté | Prix | Total |
|---|---|---|---|---|---|---|
| **Contrôler la première carte** | | | | | | |
| [Bracelet antistatique BAS1](https://www.gotronic.fr/art-bracelet-antistatique-bas1-7157.htm) | Protège la carte nue de l'électricité statique. Résistance de 1 MΩ intégrée | Toucher souvent un métal relié à la terre : moins sûr | Manipuler la carte nue | 1 | 3,90 | 3,90 |
| [Cordons à pointes fines TL80](https://www.gotronic.fr/art-jeu-de-cordons-pointes-tl80-40075.htm) | Touchent un seul bout d'un petit composant | TL70 silicone, 22,90 € | [Courts-circuits](../../outils/mesures/README.md#3--courts-circuits-de-la-carte-usb-à-froid), [3,3 V](../../outils/mesures/README.md#4--33-v-de-la-carte-usb) | 1 | 13,95 | 13,95 |
| [Mesureur USB AT34](https://www.gotronic.fr/art-appareil-de-mesure-usb-at34-31541.htm) | Montre le courant dès le branchement : 0,4 A au plus d'après le calcul. **Il ne le limite pas** | TC66C, 39,90 €, en USB-C | [Première mise sous tension](../../outils/mesures/README.md#4--33-v-de-la-carte-usb) | 1 | 15,95 | 15,95 |
| [Adaptateur USB-A vers USB-C](https://www.gotronic.fr/art-adaptateur-usb-a-vers-usb-type-c-39890.htm) | Relie l'AT34, en USB-A, au câble USB-C du panier 1 | Un câble USB-A vers USB-C | [Première mise sous tension](../../outils/mesures/README.md#4--33-v-de-la-carte-usb) | 1 | 4,30 | 4,30 |
| **Boîtier** | | | | | | |
| [PETG bleu ciel](https://www.gotronic.fr/art-bobine-de-fil-petg-1-75-mm-petg175b-39212.htm), 750 g | Couvercle clair, sans carbone ni métal. Inutile si tu fais imprimer les pièces | Gris, 1 kg, 29,90 € | Imprimer le boîtier | 1 | 24,40 | 24,40 |
| Vis et écrous en **nylon** | Pas de métal près des antennes. Taille et nombre fixés avec le nouveau boîtier | Assortiment nylon | Fermer le boîtier | 1 | à vérifier | |
| **Port** | | | | | | |
| GoTronic | Point relais, sous 120 € d'achats | | | 1 | 5,90 | 5,90 |

**Total du panier 2 : 68,40 €**

**Pas d'alimentation de labo** : un fusible réarmable, à l'entrée de la carte, coupe un court-circuit. Le contrôle à froid passe quand même avant.

## Panier 3 : facultatif, ou à emprunter

| Article retenu | Pourquoi | Autre choix | Sert à | Qté | Prix | Total |
|---|---|---|---|---|---|---|
| [Oscilloscope DSO-200](https://www.gotronic.fr/art-oscilloscope-portable-dso-200-38026.htm) | Le moins cher lu qui suffit : [pourquoi](#creux-du-33-v). Seulement si la carte redémarre seule | À emprunter dans un fablab, 20 MHz ou plus | Creux du 3,3 V | 1 | 49,90 | 49,90 |
| [Fil émaillé de 1,0 mm](https://www.gotronic.fr/art-fil-emaille-1-0-mm-3562.htm), 16 m | Antenne de secours de 17,3 cm, si l'antenne imprimée ne suffit pas. Gratter l'émail au bout à souder | Un fil de cuivre rigide récupéré, 0,8 à 1 mm | Antenne de secours | 1 | 11,90 | 11,90 |
| [Brucelles 7SA](https://www.gotronic.fr/art-brucelles-7sa-16959.htm) | Tiennent la petite pièce de 2 mm à déplacer pour choisir cette antenne (R17 vers R18) | Une pince à épiler fine | Antenne de secours | 1 | 4,70 | 4,70 |
| [Flux sans nettoyage MOB39](https://www.gotronic.fr/art-flux-sans-nettoyage-mob39.htm), 5 cc | Aide à dessouder cette pièce sans arracher sa pastille. Poser avec un cure-dent | FLUX10, 5,90 € | Antenne de secours | 1 | 10,40 | 10,40 |
| [Adaptateur USB vers UART CP2102N](https://www.gotronic.fr/art-convertisseur-usb-serie-cp2102n-35229.htm) | Recharge le firmware si la prise USB de la carte est abîmée. **Signaux en 3,3 V, jamais 5 V.** Connecteurs à souder, sur lui et sur la carte | DFR0065, 15,50 €, 3,3 ou 5 V | Secours du firmware | 1 | 8,50 | 8,50 |
| NanoVNA | Accorde l'antenne. Seulement si la portée déçoit | À emprunter | Réglage de l'antenne 433 MHz | 1 | à vérifier | |

**Total du panier 3 : 85,40 €**

## Multimètre relié au MacBook

**Retenu : OWON XDM1041.** Il parle un langage ouvert (SCPI) sur un simple port série : pas de logiciel Windows.

| | **OWON XDM1041** | UNI-T UT61E+ | UNI-T UT8802E |
|---|---|---|---|
| Prix | 126,00 € | à vérifier | 169,00 € |
| Forme | Table, sur secteur | Portable, 4 piles | Table |
| Plus petite gamme de courant continu | 500 µA, pas de 0,01 µA | 220 µA, pas de 0,01 µA | 200 µA, pas de 0,01 µA |
| Plus grande | 10 A | 10 A | 20 A |
| Fusibles | 600 mA et 10 A | 1 A et 10 A | Non trouvés |
| Bip de continuité | Seuil réglable, 50 Ω au départ | Sous 50 Ω | Oui, seuil non trouvé |
| Chute de tension en mesure de courant | **Absente du manuel** | Absente du manuel | Absente de la fiche |
| Liaison USB | Puce CH340, port série, 115 200 bauds | Module USB HID | USB HID (CP2110) |
| Sur Mac | Port série standard, `pyserial` | [dmm-tools](https://github.com/antoinecellerier/dmm-tools) : modèle vérifié, Mac essayé avec un autre câble | Même logiciel, mais « expérimental » |
| Sources | [Manuel](https://cdn.shopify.com/s/files/1/0527/2692/3444/files/XDM_1041_manual.pdf), [commandes](https://github.com/TheHWcave/OWON-XDM1041) | [Manuel](https://storage.ua.prom.st/2766772_ut61_english_manual.pdf) | [Fiche](https://www.gotronic.fr/art-multimetre-de-table-ut8802e-7724.htm) |

**À savoir avant d'acheter** : je n'ai trouvé aucun essai publié du XDM1041 sur un Mac Apple Silicon. C'est probable, car sa puce CH340 a un [pilote pour macOS 11 et plus](https://github.com/WCHSoftGroup/ch34xser_macos), mais pas prouvé. À contrôler dès la réception, dans le délai de retour. Préférer l'UT61E+ pour un appareil à piles, à emporter au garage.

**Le relier au Mac est la raison de ce choix.** Les mesures restantes, 5 V, 3,3 V et courts-circuits, sont simples : sans la lecture par Claude, un multimètre portable d'entrée de gamme suffirait.

**Ce que le XDM1041 ne mesure pas** :

- un creux de moins d'une seconde : il affiche une moyenne ;
- le signal radio 433 MHz ;
- la borne où est le cordon rouge : le Mac ne peut pas le savoir.

### Creux du 3,3 V

Le C6 et l'émetteur tirent des pics de courant pendant les émissions. La simulation de la carte USB donne 3,24 V au pire, pour 3,0 V exigés : à mesurer sur C4 et C5. Le DSO-200 suffit pour voir leur effet sur le 3,3 V : 200 kHz, 10 mV à 20 V par division, 10 µs par division, déclenchement unique. Il ne verra pas un creux plus court que quelques microsecondes : dans ce cas, emprunter un oscilloscope de 20 MHz ou plus.

## Quelle étape demande quoi ?

| Étape | Panier |
|---|---|
| [Essai 1](../essais/1-montage.md), montage et antenne | 1 |
| [Essai 2](../essais/2-thread.md), Thread | 1 |
| [Essai 3](../essais/3-flipper.md), Flipper Zero | 1 |
| [Essai 4](../essais/4-bladerf.md), bladeRF | 1 |
| [Essai 5](../essais/5-portes.md), portes | 1 |
| Contrôle et mise sous tension de la carte USB | 1 (multimètre, hub, câble) et 2 |
| Boîtier | 2 |
