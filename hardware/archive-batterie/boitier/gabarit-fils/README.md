# Gabarit : ranger les fils de la batterie

Une tranche du vrai boîtier à l'échelle 1:1, avec une fausse carte et une fausse batterie. Elle sert à répondre à une question : **avec quelle longueur de fil peut-on fermer le boîtier sans pincer ni tirer les fils ?**

**État : dessiné et contrôlé par calcul. Jamais imprimé, aucun essai fait.** La poche des fils et la carte ne changent pas avant les résultats.

![Vue éclatée du gabarit](eclate.jpg)

## Imprimer

Mêmes plastique et réglages que le futur boîtier, échelle 100 %, sans support, dans l'orientation des fichiers.

| Pièce | Fichier | Différence avec le vrai boîtier |
|---|---|---|
| Fond | [`fond.stl`](fond.stl) | Coupé à gauche et à droite, avec quatre équerres à l'extérieur |
| Plateau | [`plateau.stl`](plateau.stl) | Coupé aux mêmes endroits |
| Couvercle | [`couvercle.stl`](couvercle.stl) | Coupé, et sans les bourrelets de fermeture : un fil coincé le soulève |
| Fausse carte | [`carte.stl`](carte.stl) | Trous de J2 et bloc à la place de l'USB |
| Fausse batterie | [`batterie.stl`](batterie.stl) | 35 × 53 × 6,5 mm, creuse : elle garde le fil en trop |
| Pige | [`pige.stl`](pige.stl) | Cylindre de 7,8 mm : le pli le plus serré admis, par hypothèse |

Assemblage : [`gabarit-fils.step`](gabarit-fils.step). La poche, l'encoche du plateau et le dessous du couvercle sont identiques au boîtier.

À prévoir aussi :

- un connecteur **JST S2B-PH-K-S**, le même que J2, et une goutte de colle ;
- un câble à fiche **PHR-2** (JST-PH, 2 mm), d'au moins 180 mm, **avec la même gaine que celui de la batterie choisie** : silicone et PVC ne se plient pas pareil ;
- 4 vis et 4 écrous M2.5, pied à coulisse, feutre fin, ruban adhésif, cales de 0,1 à 0,5 mm.

**Jamais de vraie batterie dans cet essai, et rien sous tension.** Ne pas couper le câble d'une LiPo.

## Préparer

1. Mesurer la fausse carte (62,0 × 50,0 mm) et la largeur intérieure de la poche (17,0 mm). À plus de 0,3 mm d'écart, régler l'imprimante et recommencer.
2. Mesurer un fil. S'il ne fait pas 1,3 mm, changer `FIL` dans [`gabarit_fils.py`](gabarit_fils.py) et réimprimer la batterie et la pige.
3. Enfoncer le connecteur dans la carte, ouverture vers le bord, et le coller. Le **+** gravé est à gauche.
4. Visser la carte sur le plateau, écrous dessous.
5. **Témoin sans fils** : tout assembler, poser le couvercle et mesurer le jeu aux quatre coins. Au-delà de 0,2 mm, ébavurer d'abord.
6. Passer les deux fils par les trous de la fausse batterie, de l'intérieur vers l'extérieur, **avant** de sertir la fiche, ou retirer les contacts de la fiche puis les remettre.

## Essayer

![La poche, couvercle retiré](poche.jpg)

Longueurs : **75, 85, 90, 100, 120 et 140 mm**, de la batterie à l'arrière de la fiche. Cinq essais chacune, dans un ordre mélangé.

1. Régler la longueur, scotcher le fil en trop dans la batterie, puis faire un trait de feutre sur chaque fil **au ras de sa sortie**.
2. Poser la batterie dans le fond, fils vers la poche.
3. Tenir la carte environ 40 mm au-dessus et enfoncer la fiche.
4. Descendre la carte. Un doigt peut guider les fils, sans outil.
5. Poser le couvercle bien droit, sans appuyer. Mesurer le jeu aux quatre coins et noter le plus grand.
6. Retirer le couvercle, photographier la poche de dessus, regarder les fils. Recommencer tout le montage pour l'essai suivant.

| Critère | Réussi si |
|---|---|
| C1 Branche | La fiche entre à fond, traits de feutre immobiles |
| C2 Descend | Le plateau touche ses appuis sans forcer |
| C3 Couvercle | Jeu au plus 0,1 mm au-dessus du témoin |
| C4 Gaine | Ni écrasée, ni entaillée, ni marquée |
| C5 Courbure | Aucun pli plus serré que la pige, surtout aux deux bouts |
| C6 Traction | Traits immobiles et fiche toujours à fond après l'essai |
| C7 Zone radio | Aucun fil ne dépasse à gauche du gabarit |
| C8 Ouverture | Le couvercle part sans accrocher un fil |

Noter **tous** les essais, échecs compris, sur la [fiche à imprimer](fiche-resultats.pdf). Ne pas changer les critères en cours de route.

## Conclure

1. Une longueur passe si ses **cinq essais** réussissent **tous** les critères.
2. Choisir une longueur dont les voisines passent aussi : le câble acheté ne fera pas la cote exacte.
3. Refaire cinq essais avec la batterie retournée : les fils sortent alors 10 mm plus à droite.
4. Confirmer par **20 montages**, dont 10 par une personne qui découvre. Cinq réussites sur cinq n'excluent pas 45 % d'échecs ; vingt sur vingt ramènent cette limite à 14 % (à 95 % de confiance).
5. Aucune longueur ne passe : noter où les fils coincent, avec photos. C'est la seule raison de modifier le boîtier.

## Ce que le gabarit ne dit pas

- Le clic de fermeture et l'effort des crochets, retirés ici.
- Les pattes soudées de J1 et les petits composants, absents de la fausse carte.
- Le gonflement ou la sortie de fils exacte de la batterie achetée : adapter `BATTERIE` et `SORTIE`, puis réimprimer.
- L'effet du câble sur les antennes, à mesurer avec la [vraie carte](../../docs/F-mesures-prototype.md).

Un dernier essai dans le boîtier complet reste donc nécessaire.

## Modifier

```bash
pip install cadquery==2.8.0
python3 hardware/archive-batterie/boitier/gabarit-fils/gabarit_fils.py               # écrit les STL et le STEP
python3 hardware/archive-batterie/boitier/gabarit-fils/gabarit_fils.py --verifier    # formes, collisions, J2, STL
```

Les cotes viennent de [`boitier.py`](../boitier.py) et de la carte KiCad. La CI échoue si le gabarit ne leur correspond plus.
