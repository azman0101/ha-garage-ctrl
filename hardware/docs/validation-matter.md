# Recette des commandes Matter sur banc simulé

Observer les demandes d’émission avec un adaptateur RF factice. Compter une séquence de trames répétées comme une seule impulsion logique. Une émission terminée ne confirme aucun mouvement de porte.

| Scénario | Critère d’acceptation |
|---|---|
| Démarrage, état ON sauvegardé, redémarrage pendant émission | Zéro reprise automatique, deux points de terminaison au repos |
| ON porte 1, retransmission de la même transaction | Une impulsion porte 1, aucune porte 2 |
| OFF, retour automatique ou lecture d’attribut | Aucune émission |
| Deux demandes concurrentes | Aucune superposition, résultat explicite pour la demande refusée |
| Ordre expiré ou reconnexion Thread | Aucune exécution différée d’un ancien ordre |
| Batterie sous 3,4 V, lecture invalide ou code absent | Émission refusée et diagnostic accessible selon l’état d’alimentation |
| Perte du réseau, reconnexion puis nouvel ordre valide | Aucune émission spontanée, reprise normale sur nouvel ordre |

Tester les deux portes symétriquement. Préciser le traitement de Toggle et des commandes groupées. Conserver la distinction entre la disponibilité de la passerelle, l’émission RF et l’état physique de chaque porte.

Mesurer séparément le courant moyen en régime établi, en recherche de réseau et en reconnexion. Pour chaque essai, relever intervalle de réveil, latence, durée d’observation et capacité utile de la batterie. Vérifier la couverture Thread à l’emplacement prévu.
