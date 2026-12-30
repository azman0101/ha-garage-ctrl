# Qualification RF du prototype

## Démarrage

Les documents B et E indiquent respectivement 5 ms et 2 ms entre la mise sous tension et la modulation. Vérifier la révision de la fiche du MICRF113, le temps de stabilisation du quartz et le délai réel jusqu’au premier front haut, synchronisation basse comprise. À l’oscilloscope, relever VDD_RF et RF_ASK au démarrage puis à l’arrêt. ASK doit rester bas hors alimentation.

## Banc et antenne

1. Reproduire le maximum du modèle de réseau à 534 MHz et son atténuation aux harmoniques. Le modèle sur 50 Ω ne donne ni rendement d’antenne ni puissance rayonnée.
2. Sur carte hors tension, isoler la chaîne active en retirant R17. Étalonner au bout du coaxial et mesurer côté antenne de R17, réseau Pi inclus. Conserver une carte intacte comme témoin.
3. Relever S11 à 433,92 MHz et la fréquence du minimum, boîtier fermé et batterie en place. Viser S11 inférieur à −10 dB. Ne raccourcir que si le déplacement mesuré va dans le bon sens.
4. Comparer à une carte avec fil de 17,3 cm et R18 seule. Consigner les valeurs de C13 à C16, L2 et L3. Vérifier séparément la puissance et les harmoniques avec un équipement adapté.
5. Pour chaque porte, consigner le modèle de récepteur, le format appris, la distance et les réussites sur le nombre d’essais supervisés. Vérifier les télécommandes existantes. Garder la zone de mouvement libre.

Aucune mesure physique n’est acquise à ce stade.
