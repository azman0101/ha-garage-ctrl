# Essai 5 : chaque porte, sous surveillance

**But :** chaque moteur accepte notre code. **Une porte à la fois. Personne ni véhicule dessous.**

## Matériel

- Montage réussi aux essais 1 à 4
- Télécommandes actuelles, et **une deuxième personne** qui surveille la porte
- Notice de chaque moteur. 230 V sous le capot : ne toucher que le bouton ENC/RADIO

## Étapes (carte moteur ZL56 ; pour l'autre moteur, suivre sa notice)

1. Vérifier que les télécommandes actuelles marchent.
2. Petits interrupteurs 1 et 2 sur **OFF**. **Sur ON avec ENC/RADIO, ils effacent toutes les télécommandes.**
3. À 1–3 m, maintenir ENC/RADIO : la lumière clignote. Sans relâcher, appuyer sur BOOT, **une fois** pour la porte 1, **deux fois** pour la porte 2.
4. Lumière fixe : c'est appris. Relâcher.
5. Refaire le même appui sur BOOT : la porte doit démarrer. Vérifier l'ancienne télécommande.
6. Depuis l'emplacement prévu, faire 20 ordres avec Home Assistant. Regarder la porte avant chacun et laisser reposer le moteur.

## Résultat attendu

20 mouvements sur 20, et les anciennes télécommandes marchent toujours.

| Date | Porte | Code appris ? | Mouvements / 20 | Distance | Anciennes télécommandes ? | Réussi ? |
|---|---|---|---|---|---|---|
| | 1 | | | | | |
| | 2 | | | | | |

## En cas d'échec

| Problème | Essayer |
|---|---|
| La lumière ne devient pas fixe | Se tenir à 1–3 m, vérifier DATA et l'antenne. Sinon, dans Home Assistant : action `esphome.garage_gateway_set_code`, `door: 1`, `code` de 3 chiffres hexa (12 bits), puis réapprendre |
| Appris, mais portée faible | Fil d'antenne droit de 17,3 cm, 5 V présent. La carte finale aura une autre antenne |
| Une ancienne télécommande ne marche plus | Arrêter. La réapprendre avec la notice du moteur |
| La porte bouge sans ordre | **Débrancher la carte.** Noter l'heure et le journal |
