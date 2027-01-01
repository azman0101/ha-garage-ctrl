# Essai 4 : durées vues par la bladeRF

**But :** mesurer le rythme exact du signal. **Ne jamais relier l'émetteur à la bladeRF par un câble.**

## Matériel

- Montage de l'essai 3, toujours loin des portes
- bladeRF x40 et antenne 433 MHz sur l'entrée RX, ordinateur
- `bladeRF-cli`

## Étapes

1. Se placer à quelques mètres, gain manuel au minimum.
2. Régler le centre à 434,170 MHz, 2 Méch/s, bande de 1,5 MHz ([détails](../../hardware/docs/F-mesures-prototype.md#2-observer-la-trame-du-prototype)).
3. Lancer une capture de 3 s, puis appuyer **une seule fois** sur « Porte 1 ».
4. Refaire avec « Porte 2 ».
5. Comparer chaque capture aux valeurs ci-dessous.

## Résultat attendu

| | Attendu | Porte 1 | Porte 2 |
|---|---|---|---|
| Date | | | |
| Gain RX et distance | au choix, à noter | | |
| Porteuse | proche de 433,92 MHz | | |
| Impulsion courte | 320 µs | | |
| Période | 47,68 ms | | |
| Répétitions | 20 | | |
| Durée visible | 929,3 ms | | |
| Seconde séquence | aucune | | |
| Écrêtage | aucun | | |
| Réussi ? | | | |

**Une capture contient le code de la porte : la garder chez soi, puis l'effacer.**

## En cas d'échec

| Problème | Essayer |
|---|---|
| Début ou fin coupés | Capture plus longue : l'ordre met quelques secondes à partir |
| Signal écrêté | Baisser le gain ou s'éloigner |
| Moins de 20 répétitions, capture entière | Défaut d'émission : noter le journal, ne pas faire l'essai 5 |
| Impulsions trop longues, période juste | Récepteur saturé ou module FS1000A : s'éloigner, essayer l'autre module |
