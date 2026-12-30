# Vérifications sur chaque demande de fusion

| Tâche | Critère | Diagnostic à conserver |
|---|---|---|
| Encodeur sur PC | GCC puis test/check.py avec rtl_433 depuis firmware/came-test | Cas en échec et versions |
| Compilation PlatformIO | esp32, esp32s3 et esp32c3 | Taille et résultat par cible |
| ngspice | Quatre modèles exécutés et mesures requises présentes | Valeurs numériques et unités |
| KiCad | ERC et DRC sans erreur, parité schéma et aucune liaison manquante | Rapports complets et écarts d’avertissements |
| Fabrication | BOM et CPL des deux fournisseurs régénérés dans une copie propre | Différences de références, positions et rotations |
| Archive | Intégrité ZIP, huit couches attendues et deux fichiers Excellon | Liste des fichiers et variante de pochoir |

Épingler les versions d’outils et les bibliothèques KiCad. Distinguer une mesure ngspice absente d’un code de sortie lié au mode batch. Ne pas comparer les ZIP octet par octet lorsque seuls les horodatages varient.

Exécuter les contrôles en lecture seule sur le dépôt distant. Ne pas relancer gen_pcb.py sur une carte retouchée. Vérifier avant commande la disponibilité de U1, la polarité de J2 et les empreintes imprimées à taille réelle. Ces vérifications manuelles restent à consigner séparément.
