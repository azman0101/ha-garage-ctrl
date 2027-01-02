# F – Mesures sur prototype

**Aucune mesure n'est faite à ce stade.** Noter les résultats ici.

## Premier exemplaire

Une seule carte rev B.1 est équipée et mise en service. Les autres attendent ces trois résultats :

| Mesure | Seuil | Si le seuil n'est pas tenu |
|---|---|---|
| 3,3 V sur C5, J2 à 3,4 V, USB débranché, Thread et 433 MHz en même temps | Minimum **> 3,0 V**, aucun redémarrage | Revoir U3 ou le chemin d'alimentation |
| Batterie seule, au repos | **≤ 180 µA** en moyenne sur 10 min | Revoir la veille du firmware, puis les fuites de la carte |
| Radio | [20 réussites sur 20 par porte ; avec un VNA, S11 < −10 dB après réglage](#radio-43392-mhz) | Reprendre le réglage, puis essayer le fil (R18) |

180 µA correspond à 6 mois avec 1000 mAh ([calcul](H-lipo-ou-aaa.md#autonomie)). **L'estimation actuelle, 280 à 540 µA, dépasse cet objectif.** La mesure dira de combien ; refaire l'essai avec `loop_interval: 1s` donne la part de la boucle d'ESPHome (BOOT est alors inutilisable).

**Point ouvert : U3 garantit 250 mA, Espressif en conseille 350.** La simulation passe, mais elle ne tranche pas : la première mesure le fera.

## Alimentation et charge

Utiliser une cellule protégée de 500 mAh ou plus. Ne pas laisser le chargeur injecter son courant dans une alimentation de laboratoire. La LED de charge ne donne pas le courant de la cellule : intercaler un ampèremètre côté J2.

| Essai | À relever | Attendu |
|---|---|---|
| J2 à 3,4 V, USB débranché, émission 433 MHz et Thread en même temps | Minimum du 3,3 V à l'oscilloscope, sur C5 | > 3,0 V, aucun redémarrage |
| Batterie seule, au repos, 10 min | Courant moyen | ≤ 180 µA |
| Batterie, USB sur chargeur | Courant de la cellule, température de U2 | ~196 mA, U2 stable |
| Fin de charge, USB sur chargeur puis sur ordinateur | LED, tension et courant de la cellule | 4,20 V, LED éteinte sur chargeur |
| Branchement et retrait de l'USB pendant une émission | Minimum du 3,3 V, redémarrages | Aucun redémarrage |
| Batterie seule, USB débranché | VBUS résiduel, état de « USB branché » | Proche de 0 V, « débranché » |
| USB seul, sans batterie | Démarrage, ondulation de VBAT | Non garanti |

<!-- videos:alimentation:debut (généré, modifier docs/training/videos.yaml) -->

**Vidéos**

- [Nordic PPK2 First Look: Does My ESP32 Match the Spec Sheet?](https://www.youtube.com/watch?v=D_GeCXIrokI&t=281s) (Nerdy Exile, EN, 9:59) : ESP32-C6 en veille et en émission
- [#386 How to measure low Currents for ESP/Arduino?](https://www.youtube.com/watch?v=LUB8RWzzLWc&t=105s) (Andreas Spiess, EN, 17:35) : limites du multimètre, puis PPK2
- [Using Rigol Oscilloscope Trigger to detect voltage drop](https://www.youtube.com/watch?v=tSFLTRMYXEA&t=98s) (Louie Earle, EN, 3:10) : capturer une chute de tension
- [Lesson 4: Triggering Part 1](https://www.youtube.com/watch?v=j2vch6wAddc&t=94s) (Keysight Hands-On, EN, 6:04) : déclenchement de l'oscilloscope

*Vidéos non visionnées. Transcription lue : 4 sur 4. Les autres passages viennent des chapitres YouTube.*

<!-- videos:alimentation:fin -->

Si le 3,3 V passe sous 3,0 V ou si la charge ne s'arrête pas sur chargeur, revoir U3 ou le chemin d'alimentation avant toute autre fabrication.

## Réveil Thread : 1, 2 ou 3 s

**Le réglage de référence est 1 s.** Cet essai facultatif dit si 2 s, ou 3 s, économise vraiment la batterie sans faire refuser d'ordres ([pourquoi ce risque](H-lipo-ou-aaa.md#réveil-thread--1-2-ou-3-s)).

- **Les 60 ordres** : seulement sur le montage DevKit, **FS1000A débranché**.
- **Le courant** : seulement sur la carte rev B.1, au repos, sans envoyer d'ordre.

1. Faire tout l'essai à 1 s, puis à 2 s, avec le réglage « Réactivité ». Pour 3 s, ajouter en local `"Essai (3 s)"` à la fin des options de `reactivite.yaml`. Garder la limite de 5 s.
2. Courant : batterie seule, USB débranché, 10 min.
3. Ordres : ajouter ce script à Home Assistant, puis le lancer. Il envoie un ordre toutes les 10 à 13 s, au hasard pour tomber à tous les moments du cycle. Un refus est noté et l'essai continue, **sans renvoyer l'ordre**. Fermer le journal sans fil de la carte : ses messages changent les réveils. Script essayé sur PC seulement, avec le vrai Home Assistant et une carte simulée.

```yaml
script:
  essai_reveil_thread:
    sequence:
      - repeat:
          count: 60
          sequence:
            - delay: {milliseconds: "{{ range(10000, 13001) | random }}"}
            - variables: {debut: "{{ now().timestamp() }}", reponse: {ticket: 0}}
            - action: esphome.garage_gateway_door_ticket
              data: {door: 1}
              response_variable: reponse
              continue_on_error: true
            - variables: {attente: "{{ ((now().timestamp() - debut) * 1000) | round(0, 'ceil') | int }}"}
            - if: "{{ reponse.ticket > 0 }}"
              then:
                - action: esphome.garage_gateway_door_press
                  data: {door: 1, ticket: "{{ reponse.ticket }}", elapsed_ms: "{{ attente }}"}
                  continue_on_error: true
            - action: system_log.write
              data:
                level: warning
                message: "Essai {{ repeat.index }} : ticket {{ 'reçu' if reponse.ticket > 0 else 'absent' }} en {{ attente }} ms, fin à {{ ((now().timestamp() - debut) * 1000) | int }} ms"
```

4. Lire le journal de Home Assistant. Chaque essai y a sa ligne, précédée d'une erreur s'il a échoué :

| Erreur juste avant la ligne | Résultat à noter |
|---|---|
| Aucune | Accepté |
| « ordre trop ancien » | **Refus** |
| « aucune emission » | Échec radio, à compter à part |
| Autre erreur, ou ticket absent | Erreur de réseau, à compter à part |

La durée jusqu'au ticket donne le moment de l'appui : c'est à peu près l'attente du premier réveil. La durée totale comprend environ 1 s d'émission.

| Réveil | Courant moyen | Durée totale, médiane et maximum | Refus, ticket reçu en moins de 1 s | Refus, 1 à 2 s | Refus, plus de 2 s | Refus / 60 | Échecs radio ou réseau |
|---|---|---|---|---|---|---|---|
| 1 s | | | | | | | |
| 2 s | | | | | | | |
| 3 s | | | | | | | |

**Au moindre refus à 2 s ou 3 s, revenir à 1 s.** Aucun refus sur 60 laisse encore possible un taux d'environ 5 %.

## Radio 433,92 MHz

| Essai | À relever | Attendu |
|---|---|---|
| Début et fin d'émission, à l'oscilloscope | VDD_RF (côté C9) et RF_ASK | 5 ms entre l'alimentation et la trame ; RF_ASK à 0 avant et après |
| Trame émise, lue au Flipper Zero | Protocole, longueur, code | CAME, 24 bits, le code affiché par `show_codes` |
| S11 côté antenne de R17, carte dans son boîtier, batterie en place | S11 à 433,92 MHz, fréquence du minimum, valeurs de C15, L3 et C16 | < −10 dB après [réglage](C-routage-rf-antenne.md#réglage) |
| Même essai avec le fil de 17,3 cm (R18, sans R17) | S11, portée | Comparaison avec l'antenne imprimée |
| Puissance et harmoniques à 868 MHz et 1,30 GHz | Niveau, pour chaque antenne | Conforme au cadre de la doc C ; demande un analyseur de spectre |
| Chaque porte, zone de mouvement libre et surveillée | Distance, réussites sur 20 essais, anciennes télécommandes | 20/20 depuis l'emplacement prévu |

## Essai de bout en bout avec le SLZB-MR4U et la bladeRF x40

**Objectif avant commande du PCB** — Depuis Home Assistant, vérifier que les boutons « Porte 1 » et « Porte 2 » déclenchent chacun la bonne séquence radio à l’emplacement prévu. La réception par la bladeRF confirme une émission. Seul un essai supervisé sur chaque moteur confirme le mouvement.

```text
Home Assistant (API ESPHome) → réseau local IPv6 → routeur de bordure Thread
    → ESP32-C6-DevKitC-1 → GPIO10 → FS1000A → 433,92 MHz → récepteur CAME
                                                  └──→ bladeRF x40 (RX) → PC
```

### 1. Valider Thread sans émetteur

- Sur le [SMLIGHT SLZB-MR4U](https://smlight.tech/products/slzb-mr4u), relever le rôle des deux radios et la version de SLZB-OS. Conserver le coordinateur Zigbee existant. Si le CC2674P10 gère Zigbee et que l’EFR32MG26 est libre, ce dernier peut servir à Thread. Vérifier où tourne le service de routeur de bordure (OTBR) avant toute reconfiguration.
- Dans [Home Assistant → Thread](https://www.home-assistant.io/integrations/thread/), identifier le réseau utilisé par le routeur de bordure. Vérifier IPv6 et la découverte mDNS. Copier le code TLV du réseau actif et l'envoyer à la carte avec [`python3 reseau.py`](../../docs/utilisation/README.md). L’intégration ESPHome utilise sa propre clé API.
- Laisser le FS1000A débranché. Suivre le [guide du montage d'essai](../../firmware/gateway/README.md#montage-dessai) avec `devkit-c6.yaml`. Vérifier que « Garage » et les deux boutons sont accessibles depuis l’emplacement prévu. Tester le redémarrage et la reconnexion. Couper la liaison, appuyer, la rétablir après 10 s : l’appui doit être refusé (« ordre trop ancien »). Relever aussi la durée d’un appui normal, attendue sous 5 s. Terminer ces essais avant de raccorder l’émetteur.

### 2. Observer la trame du prototype

Hors tension, relier VCC au 5 V, GND à la masse et DATA à GPIO10 du kit C6. Utiliser le FS1000A 433,92 MHz avec un fil droit de 17,3 cm sur ANT. Effectuer les essais de banc avant apprentissage avec deux codes d’essai distincts, inconnus des moteurs.

Brancher la **Nuand bladeRF 1.0 x40** (FPGA 40 kLE) au PC par USB et une antenne 433 MHz à son entrée RX. Utiliser uniquement la réception par voie aérienne. **Ne jamais relier directement la sortie de l’émetteur à RX.** Commencer à quelques mètres, au gain manuel minimal. Éloigner le récepteur si le signal sature.

| Réglage initial | Valeur |
|---|---|
| Logiciels | libbladeRF et bladeRF-cli pour l’acquisition, GNU Radio ou Python pour l’analyse |
| Centre RX | 434,170 MHz, porteuse attendue à −250 kHz du centre pour éviter la composante continue |
| Débit et bande passante | 2 Méch/s complexes et 1,5 MHz, relever les valeurs réellement appliquées |
| Capture | SC16 Q11, 3 s soit 6 millions d’échantillons complexes à 2 Méch/s |
| Gain | Manuel, identique pour les comparaisons, sans écrêtage |

1. Enregistrer le bruit ambiant puis lancer une capture avant chaque commande. Prolonger la fenêtre si la latence Thread coupe le début ou la fin de la séquence.
2. Appuyer une seule fois sur « Porte 1 ». Observer le spectre puis l’enveloppe OOK du signal filtré autour de la porteuse. Refaire avec « Porte 2 ». Vérifier localement que le motif correspond à la porte demandée.
3. Vérifier les durées ci-dessous sur les trames intérieures. Le silence initial se confond avec le repos. Mesurer la période entre deux fronts de départ successifs. À 2 Méch/s, 320 µs correspondent à 640 échantillons.
4. Compter une séquence de 20 répétitions par commande selon [came_tx.h](../../firmware/gateway/came_tx.h). Relever toute seconde séquence inattendue. Distinguer une capture tronquée d’une émission incomplète.

| Format | Synchronisation basse | Période de trame | Durée de 20 trames | **Durée visible à la réception** |
|---|---:|---:|---:|---:|
| 24 bits par défaut | 24,32 ms | 47,68 ms | 953,6 ms | **929,3 ms** |
| 12 bits si configuré | 15,04 ms | 26,88 ms | 537,6 ms | **522,6 ms** |

La durée visible va du premier front montant au dernier front descendant : la première synchronisation, basse, ne se distingue pas du repos. L'écart avec la durée totale n'est donc pas une émission tronquée.

**Capturer, puis comparer** — dans `bladeRF-cli -i`, avec le gain choisi plus haut :

```text
set frequency rx 434.17M
set samplerate rx 2M
set bandwidth rx 1.5M
set agc off
set gain rx 10
rx config file=porte1.sc16q11 format=bin n=6M
rx start
rx wait
```

```bash
pip install numpy
python3 scripts/analyse_capture.py porte1.sc16q11 porte2.sc16q11
```

Le script compare chaque capture au tableau ci-dessus : porteuse, 320 µs, période, 20 répétitions, durée visible, séquence en trop, écrêtage. Il distingue une capture tronquée d'une émission incomplète et dit si les deux portes ont des codes différents, sans jamais les afficher. Testé sur des signaux synthétiques seulement, jamais sur une vraie capture. **Les fichiers `.sc16q11` contiennent le code : ne pas les partager.**

**Lire le code** — Flipper Zero : Sub-GHz → *Read*, 433,92 MHz, AM650. Il doit afficher CAME, 24 bits et le code donné par `show_codes` pour la porte demandée. La bladeRF sert aux durées, aux répétitions et aux niveaux.

<!-- videos:radio:debut (généré, modifier docs/training/videos.yaml) -->

**Vidéos**

- [\[FR\] Flipper zero explication complète du module SubGhz !](https://www.youtube.com/watch?v=D6_dkgZsyyA&t=319s) (Kanjian, FR, 35:47) : mode Read
- [Flipper Zero - Sub GHz - Frequency Analyzer](https://www.youtube.com/watch?v=AMFvhXeDP38) (Low Orbit Flux, EN, ~2 min)
- À lire : [Flipper Zero : lire un signal](https://docs.flipper.net/sub-ghz/read)
- [Setting up your BladeRF](https://www.youtube.com/watch?v=wGWbYtNTPkU&t=302s) (Brier & Thorn, EN, 10:25) : mise en service de la x40
- [Universal Radio Hacker SDR Tutorial on 433 MHz radio plugs](https://www.youtube.com/watch?v=sbqMqb6FVMY&t=201s) (hubmartin, EN, 12:05) : signal 433 MHz de prises télécommandées
- [low-cost 433MHz antenna shootout (eight of 'em)](https://www.youtube.com/watch?v=aodZfsLw3Ho&t=386s) (Marcel Post, EN, 11:31) : comparer huit antennes 433 MHz
- À lire : [Nuand : bladeRF x40](https://www.nuand.com/product/bladerf-x40/), [Analyser un signal OOK 433 MHz avec une bladeRF xA4 et rtl_433 (article)](https://gerboise.fr/blog/analyzing-433-mhz-signals-with-bladerf/)

*Vidéos non visionnées. Transcription lue : 5 sur 5. Les autres passages viennent des chapitres YouTube.*

<!-- videos:radio:fin -->

Conserver localement les captures IQ, les codes, les journaux sensibles et les secrets Thread/ESPHome. Partager uniquement des résultats agrégés.

### 3. Comparer les antennes et valider sur site

- Sur le PCB définitif, comparer le MICRF113 avec l’antenne imprimée intacte (R17 seule) puis avec le fil de 17,3 cm (R18 seule). Garder fixes l’alimentation, le réglage de puissance, le boîtier, la distance, le gain RX et la polarisation. Changer une seule variable à la fois. Une comparaison FS1000A contre MICRF113 change aussi l’émetteur.
- Pour chaque orientation, comparer la médiane des niveaux en dBFS pendant les impulsions hautes sur plusieurs séquences. Relever le bruit hors émission. Refaire la mesure à plusieurs positions pour repérer les effets des réflexions.
- La x40 seule ne mesure ni le S11 ni l’impédance. Sans VNA, conserver le brin intact et noter « S11 non mesuré ». Une variation du niveau reçu ne donne pas le sens de la découpe.
- Examiner séparément 867,84 et 1 301,76 MHz en réaccordant la réception. Vérifier le bruit et les effets de saturation. Sans étalonnage de la chaîne et de l’antenne à chaque fréquence, ces observations ne permettent de conclure ni sur la puissance absolue ni sur la conformité.
- Après les essais de banc, suivre les [consignes d’apprentissage et de sécurité](../../docs/essais/5-portes.md). Surveiller la zone, tester une porte à la fois et vérifier la position avant chaque nouvelle commande. Respecter les temps de repos du moteur. Consigner séparément réception radio et mouvement.

### Fiche de relevé à dupliquer par configuration

| Date et version firmware | Émetteur et antenne | Porte, distance et orientation | Gain RX | Porteuse et période | Répétitions | Niveau médian et bruit (dBFS) | Mouvements réussis / essais |
|---|---|---|---|---|---|---|---|
| À renseigner | — | — | — | — | — | — | — |
