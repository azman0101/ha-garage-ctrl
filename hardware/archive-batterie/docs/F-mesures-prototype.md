# F – Mesures prévues sur la B.1

> **Archive : carte B.1, sur batterie, à ne pas commander.** La carte suivie est la [Rev D](../../usb/README.md).

Aucune mesure n'a été faite. Radio et essais sur kit : [doc F active](../../docs/F-mesures-prototype.md).

## Premier exemplaire

Une seule carte rev B.1 est équipée et mise en service. Les autres attendent ces trois résultats :

| Mesure | Seuil | Si le seuil n'est pas tenu |
|---|---|---|
| 3,3 V sur C5, J2 à 3,4 V, USB débranché, Thread et 433 MHz en même temps | Minimum **> 3,0 V**, aucun redémarrage | Revoir U3 ou le chemin d'alimentation |
| Batterie seule, au repos | **≤ 180 µA** en moyenne sur 10 min | Revoir la veille du firmware, puis les fuites de la carte |
| Radio | [20 réussites sur 20 par porte ; avec un VNA, S11 < −10 dB après réglage](../../docs/F-mesures-prototype.md#radio-43392-mhz) | Reprendre le réglage, puis essayer le fil (R18) |

180 µA correspond à 6 mois avec 1000 mAh ([calcul](H-lipo-ou-aaa.md#autonomie)). **L'estimation actuelle, 280 à 540 µA, dépasse cet objectif.** La mesure dira de combien ; refaire l'essai avec `loop_interval: 1s` donne la part de la boucle d'ESPHome (BOOT est alors inutilisable).

**Point ouvert : U3 garantit 250 mA, Espressif en conseille 350.** La simulation passe, mais elle ne tranche pas : la première mesure le fera.

## Alimentation et charge

Utiliser une cellule protégée de 500 mAh ou plus. Ne pas laisser le chargeur injecter son courant dans une alimentation de laboratoire. La LED de charge ne donne pas le courant de la cellule : intercaler un ampèremètre côté J2.

| Essai | À relever | Attendu |
|---|---|---|
| J2 à 3,4 V, USB débranché, émission 433 MHz et Thread en même temps | Minimum du 3,3 V à l'oscilloscope, sur C5 | > 3,0 V, aucun redémarrage |
| Batterie seule, au repos, 10 min | Courant moyen | ≤ 180 µA |
| Batterie, USB sur chargeur | Courant de la cellule, température de U2 | ~196 mA, U2 stable |
| Fin de charge, USB sur chargeur puis sur ordinateur | LED, tension et courant de la cellule | 4,20 V, LED éteinte sur chargeur |
| Branchement et retrait de l'USB pendant une émission | Minimum du 3,3 V, redémarrages | Aucun redémarrage |
| Batterie seule, USB débranché | VBUS résiduel, état de « USB branché » | Proche de 0 V, « débranché » |
| USB seul, sans batterie | Démarrage, ondulation de VBAT | Non garanti |

Si le 3,3 V passe sous 3,0 V ou si la charge ne s'arrête pas sur chargeur, revoir U3 ou le chemin d'alimentation avant toute autre fabrication.
