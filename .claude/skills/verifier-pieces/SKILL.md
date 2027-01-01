---
name: verifier-pieces
description: Vérifie les pièces de la carte garage-gateway chez JLCPCB/LCSC - stock, catégorie basic/preferred/extended, frais de chargement, prix indicatif, pièces de remplacement. À utiliser avant toute commande de cartes, et dès qu'on parle de stock, de rupture, de disponibilité, de BOM à commander, de coût d'assemblage (PCBA), d'un code LCSC (C481380) ou de remplacer un composant, même sans citer JLCPCB.
---

# Vérifier les pièces

Le stock et les prix changent chaque jour : ne jamais répondre de mémoire ni avec les chiffres datés de la doc.

## Relever

Depuis la racine du dépôt, le script étant dans le dossier de cette skill :

```bash
python3 .claude/skills/verifier-pieces/scripts/pieces.py --depot . --cartes 5
```

Le script lit `hardware/scripts/circuit.py`, la source des BOM, et interroge `jlcsearch.tscircuit.com`, un catalogue public non officiel. Il n'envoie que des références de pièces. Prendre le nombre de cartes **à équiper**, pas le nombre de circuits nus. S'il n'est pas donné, utiliser 5 et le dire.

Code de retour 1 : au moins une ligne `BLOQUANT` (rupture, référence absente ou différente, catalogue muet). Une panne du catalogue n'est pas une rupture : le dire ainsi.

## Compléter

- **U1 et J2 sont hors liste**, car soudés à la main. U1 doit être en main avant de commander les cartes : reprendre le point d'attention de `hardware/docs/A-architecture-bom.md`, et chercher `--chercher "ESP32-H2-WROOM"`. Une recherche vide prouve seulement que ce catalogue ne l'a pas.
- **Lignes bloquantes, faibles ou au relevé ancien** : confirmer sur `https://jlcpcb.com/partdetail/<code LCSC>`. Si la page est illisible, demander au propriétaire de regarder.
- **Seeed** commande par référence fabricant (MPN), pas par code LCSC : ce relevé ne prouve rien sur son stock ni sur ses frais.

## Proposer un remplacement

`--chercher "<MPN, famille ou valeur>"` donne des candidats. La recherche porte sur du texte : comparer la fiche technique, le boîtier et le brochage avant de retenir une pièce.

- **Radio et antenne (U5, Y1, L1 à L3, C10 à C16)** : mêmes valeur, tolérance et diélectrique, et une bobine de facteur Q et de fréquence de résonance équivalents. Une valeur voisine désaccorde l'antenne. Sinon, ne pas remplacer.
- **Résistances et condensateurs courants** : même valeur, même boîtier 0805, tension au moins égale ; à choix égal, préférer `basic`.
- **U2, U3, U4, Q1 à Q3, D1, D2, J1** : brochage identique. Un nouveau code LCSC oblige aussi à revoir sa rotation, dans `JLC` de `circuit.py`.

Ne rien modifier sans accord. Une fois d'accord, changer `circuit.py` puis exporter avec `hardware/scripts/export_fab.sh` ; les BOM et CPL sont générés. Ne pas importer de symbole ou d'empreinte du catalogue : celles du projet sont agrandies pour la soudure à la main.

## Répondre

1. Verdict en une phrase : commande possible ou non, et pourquoi.
2. Lignes bloquantes et à surveiller, avec stock, date du relevé et action. Pas le tableau complet, sauf demande.
3. Coût indicatif : pièces, puis frais de chargement. Préciser qu'il manque les circuits, la pose, les pièces perdues, le port et la TVA. Le devis fait foi.
4. U1 et J2, toujours cités.
