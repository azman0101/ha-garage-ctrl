# Contrôle du pochoir avant commande

Le fichier F_Paste.gtp de la révision B contient des ouvertures pour U1 et R18. U1 est posé à la main. R18 reste vide avec l’antenne PCB. Les CPL JLCPCB et Seeed excluent les deux.

| Variante | U1 | R18 | Contrôle |
|---|---|---|---|
| Assemblage partiel, antenne PCB | Sans pâte | Sans pâte | Comparer aux 49 placements des deux CPL |
| Manuel, antenne PCB | Selon méthode de soudure du pad central | Sans pâte | Vérifier les ouvertures de masse et les trous |
| Variante filaire | Selon assemblage | Montée à la place de R17 | Ne jamais peupler R17 et R18 ensemble |

Vérifier la politique de pochoir du fabricant. Identifier la variante dans le manifeste. Comparer les ouvertures réelles par position et géométrie, y compris les pads multiples. Ne pas supposer que le nombre d’ouvertures est égal au nombre de composants.

Après export, contrôler que le cuivre, les masques, la sérigraphie, le contour et les perçages sont inchangés hors métadonnées. Vérifier les deux BOM et CPL et signaler explicitement si une archive déjà transmise doit être remplacée.
