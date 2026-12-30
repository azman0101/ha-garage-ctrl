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
