# Contrat de restauration des codes CAME

Une porte est définie par son format et son code. Conserver les anciens couples c1/b1 et c2/b2 jusqu’à la vérification de leur migration. Une configuration illisible doit interdire l’émission pour la porte concernée et signaler l’erreur.

| Cas simulé avec une mémoire factice | Résultat requis |
|---|---|
| Premier démarrage, stockage vide et accessible | Deux codes distincts, confirmés par relecture |
| Ancien format complet et valide | Même code et même longueur après deux redémarrages |
| Code absent, longueur absente ou format inconnu | Aucun remplacement silencieux |
| Coupure pendant une mise à jour | Ancienne ou nouvelle paire complète, jamais un mélange |
| Échec de begin, écriture courte ou relecture différente | Erreur explicite, aucun faux succès |
| Même couple proposé pour les deux portes | Rejet sans modifier les valeurs existantes |
| Modification de la porte 2 | Porte 1 inchangée |
| Démarrage ordinaire | Aucun code affiché sans demande explicite |

Valider la largeur avant tout décalage. Conserver la commande v pour l’export volontaire du banc de test. Utiliser des données fictives dans les journaux de test.
