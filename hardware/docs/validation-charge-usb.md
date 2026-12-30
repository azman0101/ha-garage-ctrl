# Validation de la charge et du partage de courant

U2 relie VBUS à VBAT. La batterie et U3 partagent VBAT. Les 196 mA programmés par R3 sont à répartir entre la cellule et le système. La LED de charge seule ne permet pas de mesurer le courant de la cellule.

| Essai à réaliser | Grandeurs à relever |
|---|---|
| USB seul, batterie absente | Démarrage, ondulation VBAT, minimum 3V3, énumération USB |
| Cellule protégée, USB présent, Thread actif | Courant USB, courant cellule signé, courant système, température U2 |
| Fin de charge au repos puis en reconnexion | Tension cellule, seuil et durée de terminaison, cycles de reprise |
| Branchement et retrait USB pendant une pointe | Minimum 3V3, réinitialisations, état de la commande RF |
| Batterie seule, USB débranché | VBUS résiduel, courant de fuite par U4 et état de VBUS_DET |

Utiliser une cellule protégée compatible avec le courant programmé ou un simulateur de batterie capable d’absorber le courant de charge. Ne pas injecter le courant du chargeur dans une alimentation de laboratoire incapable de l’absorber.

Consigner séparément les résultats pour recharge occasionnelle et alimentation USB permanente. Vérifier les limites de la cellule, du chargeur et de U3 avant de retenir un mode d’exploitation.
