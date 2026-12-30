# F – Mesures sur prototype

**Aucune mesure n'est faite à ce stade.** Noter les résultats ici.

## Alimentation et charge

Utiliser une cellule protégée de 500 mAh ou plus. Ne pas laisser le chargeur injecter son courant dans une alimentation de laboratoire. La LED de charge ne donne pas le courant de la cellule : intercaler un ampèremètre côté J2.

| Essai | À relever | Attendu |
|---|---|---|
| J2 à 3,4 V, USB débranché, émission radio et Thread | Minimum du 3,3 V à l'oscilloscope, sur C5 | > 3,0 V, aucun redémarrage |
| Batterie seule, au repos, 10 min | Courant moyen | ~0,2 mA |
| Batterie, USB sur chargeur | Courant de la cellule, température de U2 | ~196 mA, U2 stable |
| Fin de charge, USB sur chargeur puis sur ordinateur | LED, tension et courant de la cellule | 4,20 V, LED éteinte sur chargeur |
| Branchement et retrait de l'USB pendant une émission | Minimum du 3,3 V, redémarrages | Aucun redémarrage |
| Batterie seule, USB débranché | VBUS résiduel, état de « USB branché » | Proche de 0 V, « débranché » |
| USB seul, sans batterie | Démarrage, ondulation de VBAT | Non garanti |

Si le 3,3 V passe sous 3,0 V ou si la charge ne s'arrête pas sur chargeur, revoir U3 ou le chemin d'alimentation avant toute autre fabrication.

## Radio 433,92 MHz

| Essai | À relever | Attendu |
|---|---|---|
| Début et fin d'émission, à l'oscilloscope | VDD_RF (côté C9) et RF_ASK | 5 ms entre l'alimentation et la trame ; RF_ASK à 0 avant et après |
| Trame émise, lue au Flipper Zero | Protocole, longueur, code | CAME, 24 bits, le code affiché par `show_codes` |
| S11 côté antenne de R17, carte dans son boîtier, batterie en place | S11 à 433,92 MHz, fréquence du minimum, valeurs de C15, L3 et C16 | < −10 dB après [réglage](C-routage-rf-antenne.md#réglage) |
| Même essai avec le fil de 17,3 cm (R18, sans R17) | S11, portée | Comparaison avec l'antenne imprimée |
| Puissance et harmoniques à 868 MHz et 1,30 GHz | Niveau, pour chaque antenne | Conforme au cadre de la doc C ; demande un analyseur de spectre |
| Chaque porte, zone de mouvement libre et surveillée | Distance, réussites sur 20 essais, anciennes télécommandes | 20/20 depuis l'emplacement prévu |
