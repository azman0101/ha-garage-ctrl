# Garage-gateway C · revue avant fabrication

**Commande suspendue.** Vérifier les points ouverts ci-dessous avec le fabricant et une personne habituée aux cartes RF. Le film illustre B et omet JP1. Ne jamais combiner des fichiers des deux révisions. Si B est déjà partie chez le fabricant, suspendre toute substitution et demander une nouvelle revue complète pour C.

[Schéma](schema.pdf) · [Plan de pose](implantation.pdf) · [BOM](../fab/BOM.csv) · [Connexions](B2-table-connexions.md) · [Mesures](F-mesures-prototype.md)

## Décisions et composants

| Repères | Révision C | Raison et limite |
|---|---|---|
| U1 | ESP32-H2-WROOM-02C-H4S, USB série/JTAG natif | Conserver le module radio et son antenne. Vérifier certificats du suffixe acheté et conditions d’intégration. La conformité du produit fini reste à établir. Pastilles latérales et inférieures de 2 mm, soit +0,5 mm vers l’extérieur du motif nominal de 1,5 mm. Trois trous de masse Ø 0,5 mm au pas de 1 mm. |
| U3 | [AP2112K-3.3TRG1](https://www.diodes.com/assets/Datasheets/AP2112.pdf), C51118, SOT-23-5 au lieu du MCP1700 250 mA | 600 mA spécifiés dans les conditions constructeur, EN relié à VBAT, NC libre. Brochage différent. Chute typique 250 mV, maximale 400 mV à 600 mA. À 3,4 V de batterie, 3,3 V sous cette charge ne sont pas garantis. À 4,2 V et 600 mA, dissipation de 0,54 W. Ne pas utiliser cette valeur comme courant permanent. Courant de repos typique de 55 µA au lieu de 1,6 µA. |
| C3, C4 | 10 µF 0805, C15850 | C3 passe de 1 à 10 µF pour limiter le creux d’entrée. C4 reste en sortie même lorsque JP1 est ouvert. Vérifier la capacité effective sous tension. |
| JP1, TP1–TP5 | Pont à souder ouvert et cinq disques de cuivre exposés | TP1 = 5V USB, TP2 = VBAT, TP3 = 3V3 REG avant pont, TP4 = GND, TP5 = 3V3 après pont. Les croix sur le schéma indiquent qu’aucun composant ne doit être posé. |
| C5/C6, C8/C9 | 10 µF et 100 nF par circuit, 0805 | Paire U1 conservée. C8 ajouté sur U5, C10 radio conservé. |
| R20 | 15 Ω 0805 C17480 entre Q3 et VDD_RF | Limiter la charge initiale de C8. Le modèle à 3,6 V donne 2,22 V sur le rail avec R20 court-circuitée et 3,23 V avec R20. À 12,5 mA la perte continue vaut 187,5 mV. Vérifier la tenue impulsionnelle de R20 et la puissance RF. |
| J4 | 1×4 au pas de 2,54 mm, facultatif | Remplace le 1×6. Broche carrée 1 TX, 2 RX, 3 GND, 4 référence 3V3. IO13 et IO14 libres. UART logique 3,3 V, croiser TX/RX. Ne pas brancher le fil d’alimentation de l’adaptateur. |
| SW1/SW2 | RESET et BOOT | IO8 et IO9 rappelés au 3V3, IO25 à la masse par 10 kΩ. Pas de capteur ou émetteur sur ces trois broches. IO10 et IO11 pilotent U5. |

**Essai de sensibilité ngspice.** À 3,4 V, résistance totale cellule + protection + fils de 0,50 Ω et pic Thread de 156 mA couvrant l’activation de Q3 et l’émission, le minimum simulé du 3V3 passe de 2,986 V avec 10 Ω à 3,041 V avec 15 Ω. Il reste seulement 41 mV au-dessus du seuil. Ce scénario ne borne pas la dispersion des composants. Mesurer simultanément TP5 et C9 à l’oscilloscope et qualifier la batterie avant toute série.

J1 TYPE-C-31-M-12 **PCBA usine uniquement**. Les deux listes de pose comptent 51 pièces en face avant. Ni U1, J2, J3, J4, R18, JP1 ni les TP ne doivent recevoir de composant à l’usine. U1 et J2 sont à poser ensuite. Pour une première brasure, s’exercer sur une chute et faire contrôler la masse cachée de U1 par une personne équipée.

## Contrat KiCad 9

Ouvrir ensemble [le projet](../garage-gateway.kicad_pro), [les règles](../garage-gateway.kicad_dru) et la carte du même nom. Pour les importer ailleurs, utiliser les paramètres de la carte, importer les classes et contraintes du projet, puis reprendre les règles personnalisées avec les mêmes noms de nets. Les règles seules ne recréent ni les zones ni les affectations.

| Couche | Usage | Cuivre |
|---|---|---|
| F.Cu | Composants, RF, USB et signaux | 35 µm |
| In1.Cu | Plan GND continu sans piste, hors dégagements de perçage et antennes | 15,2 µm |
| In2.Cu | Plan +3V3 après JP1 | 15,2 µm |
| B.Cu | Signaux et remplissage GND | 35 µm |

Cible [JLC04161H-7628](https://jlcpcb.com/impedance), FR4 nominal 1,6 mm. Préimprégnés de 0,2104 mm et cœur de 1,065 mm. [Capacités JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities). Pistes et espacements projet ≥ 0,15 mm, isolement des classes 0,20 mm, vias 0,60/0,30 mm, cuivre à 0,30 mm du bord minimum. Classe Power de 0,50 à 0,80 mm hors masse. Signaux 0,25 mm, USB et CC 0,20 mm. Les sorties USB et la RF sont réservées avant le routage des alimentations puis des signaux lents. Les couches internes restent hors de la grille du routeur.

- [ ] Confirmer dans l’aperçu fabricant les deux couches internes, le masque, les ouvertures de pâte, les perçages et les rotations, notamment U3. Refuser toute substitution automatique. Les règles du projet sont conservatrices et ne couvrent pas tout le DFM propriétaire. Seeed doit confirmer son propre empilage et ses tolérances.
- [ ] Faire vérifier les tronçons coplanaires RF de 0,35 mm, leurs élargissements et le retour USB. Cibles de 50 Ω RF et 90 Ω différentiels USB à valider sur coupe réelle. Refaire l’accord RF dans le boîtier. Les résultats d’antenne à deux couches ne qualifient pas C.
- [ ] Confirmer l’absence de cuivre sous l’antenne H2 sur les quatre couches. Le dégagement latéral de 15 mm n’est pas garanti. Garder la batterie, le métal et les fils à distance. Valider Thread au lieu prévu.
- [ ] Faire relire le montage U3, le chargeur sans partage de puissance dédié et les transitoires par un électronicien. Essayer une seule carte avant d’équiper les autres.

## Première carte, une étape à la fois

**Arrêt immédiat** en cas de chauffe, odeur, courant en butée ou tension inattendue. Débrancher, laisser décharger et corriger avant de continuer. Utiliser un support isolant, une loupe, des lunettes et une aspiration des fumées. Ne jamais souder sous tension.

1. [ ] Imprimer le plan à 100 %, mesurer 100 × 50 mm. Poser les pièces réelles sur le papier. Vérifier pin 1, orientation des connecteurs, cathodes K, polarité JST et dégagements du boîtier.
2. [ ] Sur carte nue, faire poser J1 en usine. Pour l’essai séparé, peupler J2, U3, C3 et C4, JP1 ouvert, sans U1. Sur PCBA partielle, inspecter les 51 pièces, souder J2 et laisser U1 absent. L’alimentation se teste dans les deux cas par J2.
3. [ ] Sans USB, batterie, UART ni alimentation de labo, vérifier l’absence de tension. Mesurer en ohmmètre TP5–TP4 après stabilisation, **plus de 1 kΩ** avant pose de U1. Vérifier aussi TP3–TP4, VBAT–GND et 5V–GND. Un bip bref peut venir des condensateurs. Si la résistance reste basse, arrêter et identifier le chemin. La décharge interne de U3 peut abaisser la résistance côté TP3 lorsque EN est bas. Ne pas appliquer mécaniquement le seuil de TP5 à TP3.
4. [ ] Vérifier JP1 ouvert. USB et batterie absents, régler une alimentation de laboratoire hors sortie à 3,7 V, limite 50 mA. Relier + à J2.1 et − à J2.2. Activer, mesurer TP2, puis environ 3,3 V à TP3 et aucune alimentation à TP5, référence TP4.
5. [ ] Couper, retirer les fils et vérifier zéro volt. Fermer JP1 avec une petite goutte de brasure. Vérifier la continuité TP3–TP5 et l’absence de pont vers la masse.
6. [ ] Toujours hors tension, poser U1, contrôler les trois côtés et la pastille centrale. Compléter le montage si nécessaire. Sur alimentation limitée seule, vérifier TP5. La limite de 50 mA sert au premier essai à vide. Pour démarrer le module, relever progressivement la limite jusqu’à 350 mA après contrôle, sans USB ni batterie. Surveiller le courant et la température.
7. [ ] Retirer le bloc de labo. Vérifier au voltmètre la polarité d’une LiPo 1S protégée, puis la brancher. Ajouter le câble USB de données. Ne jamais mettre le bloc de labo sur J2 quand USB est présent. Si nécessaire, maintenir BOOT, appuyer puis relâcher RESET, relâcher BOOT. Flasher le [firmware](../../firmware/gateway/README.md) et contrôler Thread dans Home Assistant.
8. [ ] R17 seul pour l’antenne imprimée. Vérifier la présence de l’antenne avant émission. Tester à 433,92 MHz sur son propre équipement, zone de mouvement libre. À l’oscilloscope vérifier TP5 > 3,0 V sans reset à 3,4 V sur J2, USB et batterie retirés, et VDD_RF sur C9 avant ASK. Vérifier portée et température. Utiliser la bladeRF en réception par antenne, sans liaison directe à l’émetteur. Consigner les [mesures](F-mesures-prototype.md).
