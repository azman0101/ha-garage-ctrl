# Validation du bouton BOOT

Exécuter sur PC avec une horloge simulée et un espion à la place de send(). Débrancher l’émetteur pour tout essai sur carte. Rejouer les chronologies dans les trois configurations PlatformIO.

| Entrée | Émissions attendues |
|---|---|
| BOOT maintenu au démarrage puis relâché | Aucune avant un nouvel appui |
| État bas de 2 ms à 1 700 ms puis repos | Aucune |
| Rebond de 2 ms suivi d’un appui stable de 100 ms | Une seule pour la porte 1 |
| Deux appuis de 100 ms séparés par 250 ms de repos | Une seule pour la porte 2 |
| Trois appuis dans la fenêtre | Aucune |
| Appui commencé pendant une émission série | Aucun ordre différé |

Les 30 ms de stabilité s’appliquent aux deux fronts. Démarrer la fenêtre de 500 ms après relâchement validé. Tester à 499, 500 et 501 ms, ainsi qu’au débordement de millis(). Documenter la frontière exacte et la politique retenue en cas d’ambiguïté.

Dans la version initiale, un appui de 3 000 à 3 100 ms puis un autre de 3 650 à 3 750 ms déclenche la porte 1 avant le second appui. L’émission bloquante masque ce dernier. Le logiciel ne peut pas deviner un futur appui hors fenêtre. Pour exclure une erreur de porte, prévoir une sélection explicite ou une confirmation en mode apprentissage.
