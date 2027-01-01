# Voix off de l'atelier : script et direction d'acteur

Lu par `outils/voix.py --dossier voix/atelier`. Une scène par séquence de `outils/atelier.py`, dans le même ordre. La direction générale est celle du [film](../script.md) : même voix, même style.

La voix ne lit pas l'écran : elle dit le geste, l'écran garde le détail et les contrôles.

## Scène 1 : `recue`

**Voix off**
> Place à l'atelier. Débranche la batterie et l'USB, puis inspecte la carte à la loupe. Mets des lunettes, et aspire les fumées.

**À l'écran**
- La carte telle qu'elle arrive.

**Intention** : accueillant, puis précis sur la sécurité.

**À écouter** : USB.

## Scène 2 : `j2_poser`

**Voix off**
> Place J2, la prise de batterie, par le dessus. Son ouverture regarde le bord de la carte.

**À l'écran**
- J2 au-dessus de ses trous.

**Intention** : simple.

**À écouter** : J2.

## Scène 3 : `j2_dos`

**Voix off**
> Retourne la carte, et soude une première patte. Vérifie que J2 est bien à plat, puis soude la seconde.

**À l'écran**
- Les deux joints au dos.

**Intention** : posé.

**À écouter** : J2.

## Scène 4 : `courts`

**Voix off**
> U1 n'est pas encore soudé, et c'est voulu. Cherche d'abord les courts-circuits au multimètre, en mode continuité. Un bip bref est normal. S'il dure, ne branche rien.

**À l'écran**
- Les pointes sur C4, l'emplacement de U1 vide.

**Intention** : sérieux, appuyer « ne branche rien ».

**À écouter** : multimètre, courts-circuits.

## Scène 5 : `labo`

**Voix off**
> Premier essai, sans U1, sans USB, et sans batterie. Règle l'alimentation sur 3,7 volts, et limite-la à 50 milliampères. Le fil rouge va sur le pôle positif. Sur C4, tu dois lire environ 3,3 volts. Sinon, coupe, et ne soude pas U1.

**À l'écran**
- L'alimentation reliée à J2, l'emplacement de U1 vide.

**Intention** : calme et net, chaque valeur détachée.

**À écouter** : 3,7 volts, 50 milliampères, C4.

## Scène 6 : `decharge`

**Voix off**
> La mesure est bonne ? Coupe, et débranche l'alimentation. Attends que C4 descende sous 0,1 volt. Si la tension reste, décharge-le par une résistance d'un kiloohm, jamais par un court-circuit.

**À l'écran**
- J2 débranché, les pointes sur C4, l'emplacement de U1 encore vide.

**Intention** : patient, appuyer « jamais ».

**À écouter** : 0,1 volt, kiloohm.

## Scène 7 : `u1_aligner`

**Voix off**
> Mets un peu de flux, puis pose le module U1, l'antenne vers le bord droit de la carte. Chaque demi-trou doit tomber au milieu de sa pastille.

**À l'écran**
- Le module au-dessus de ses pastilles.

**Intention** : minutieux, sans hâte.

**À écouter** : flux, U1.

## Scène 8 : `u1_coins`

**Voix off**
> Tiens le module avec une pince. Soude un coin, puis le coin opposé. S'il a bougé, refonds un seul point et remets-le en place.

**À l'écran**
- Le fer sur le premier coin.

**Intention** : rassurant : une erreur se rattrape.

**À écouter** : coin opposé.

## Scène 9 : `geste`

**Voix off**
> Pose la pointe du fer contre le contact et la pastille, en même temps. Approche le fil d'étain : il fond et mouille les deux. Retire d'abord le fil. Puis éloigne le fer, et ne bouge plus rien.

**À l'écran**
- Le schéma animé, une phrase par temps du geste.

**Intention** : lent, on suit le geste des yeux. Quatre phrases, une par temps du schéma : ne pas en changer le nombre.

**À écouter** : étain.

## Scène 10 : `u1_bords`

**Voix off**
> Continue contact par contact, en changeant de côté pour laisser refroidir le module. L'étain ne doit jamais toucher la pastille voisine.

**À l'écran**
- Le fer et l'étain sur un bord.

**Intention** : régulier, appuyer « jamais ».

**À écouter** : étain.

## Scène 11 : `u1_pont`

**Voix off**
> Ici, un pont relie deux contacts. Pose du flux et une tresse à dessouder, chauffe, puis retire la tresse et le fer ensemble.

**À l'écran**
- Le pont, entouré.

**Intention** : on montre du doigt.

**À écouter** : tresse à dessouder.

## Scène 12 : `u1_dos`

**Voix off**
> Retourne la carte. Chauffe par les trois trous, et fais couler un peu d'étain vers la pastille centrale. Attention : un trou rempli ne prouve pas que le joint caché est bon.

**À l'écran**
- Les trois trous au dos.

**Intention** : franc sur ce qu'on ne peut pas voir.

**À écouter** : joint.

## Scène 13 : `essai_u1`

**Voix off**
> U1 est soudé : on recommence les contrôles. Hors tension, cherche encore les courts-circuits. Puis refais l'essai sur J2, sans USB ni batterie, avec une limite de 200 milliampères. C4 doit retrouver 3,3 volts.

**À l'écran**
- La même alimentation, U1 en place, limite à 0,20 A.

**Intention** : on retrouve un geste connu. Détacher « 200 milliampères ».

**À écouter** : 200 milliampères, C4.

## Scène 14 : `batterie`

**Voix off**
> Dernière étape : la polarité. Mesure la fiche de la batterie, et compare son pôle positif à celui de J2 avant de brancher. Ne te fie pas à la couleur des fils.

**À l'écran**
- La fiche et J2, entourées.

**Intention** : sérieux, sans dramatiser.

**À écouter** : polarité, J2.
