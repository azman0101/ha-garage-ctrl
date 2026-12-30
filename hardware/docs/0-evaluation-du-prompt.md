# 0 – Évaluation du prompt et des réponses de l'autre agent

## Contradictions du prompt

| Exigence | Problème | Décision |
|---|---|---|
| ESP32-H2-MINI-1 « à demi-trous », pastilles accessibles | Ses 53 pastilles sont **sous** le module : pas de fer, pas de contrôle visuel | **ESP32-H2-WROOM-02C-H4S** : demi-trous au pas de 1,5 mm sur 3 côtés |
| USB-C **6 broches** + flashage par D+/D- | Un connecteur 6 broches n'a que VBUS, GND et CC | **USB-C 16 broches** (HRO TYPE-C-31-M-12) |
| SYN115 **ou** CMT2119A avec quartz 13,56 MHz | Le CMT2119A exige 26 MHz et se configure en EEPROM | Famille SYN115 / **MICRF113** : 13,56 MHz × 32 = 433,92 MHz |
| LDO AP2112K **ou** MCP1700, veille très faible | Le courant de repos de l'AP2112K est de 55 µA | **MCP1700** : 1,6 µA |
| AO3401 seul pour couper le pont diviseur | Une GPIO à 3,3 V ne bloque pas un PMOS dont la source est à 4,2 V | AO3401A + **BSS138** |

## Affirmations de l'autre agent

| Affirmation | Verdict | Détail |
|---|---|---|
| L'USB-C 6 broches n'a pas de D+/D- | **Vrai** | |
| SYN115 : quartz × 32, plage 9,375–14,06 MHz | **Vrai** | |
| SYN115 : extinction automatique après ~75 ms | **Vrai pour le SYN115 seulement** | 30/75/120 ms (min/typ/max). Le MICRF113, au même brochage, n'a **pas** de veille et consomme 2 mA en continu. D'où Q3, qui coupe son alimentation : les deux puces deviennent utilisables |
| CMT2119A : 26 MHz | **Vrai** | |
| CMT2119A : configuration « I2C » | **Faux** | Bus propriétaire à deux fils (TWI) |
| MINI-1 : 53 pastilles sous le module | **Vrai** | |
| WROOM-02C « en fin de vie » | **Trompeur** | Les variantes arrêtées sont les anciennes `-H2`/`-H4`. La fiche v1.2 de `-H4S` ne porte aucune mention d'arrêt |
| Prendre plutôt le WROOM-03, « actif » | **À ne pas suivre** | Module **vertical** à souder à la vague, 11 broches au pas de 2 mm, 8 GPIO, ancienne révision de silicium |

## Ce que le système sait faire, et ne sait pas faire

- **Deux portes** : deux codes indépendants en mémoire non volatile, exposés comme deux entités dans Home Assistant.
- La carte **émet seulement**. Elle ne copie pas une télécommande : elle s'apprend dans le récepteur comme une télécommande neuve, ou l'on saisit un code 12 bits existant.
- **Code fixe CAME 12/24 bits uniquement** (familles TOP, TAM). Les récepteurs TWIN et ATOMO (clé ou code tournant) ne sont **pas** pris en charge. La télécommande TTS44FKS du projet est à code fixe ; **reste à vérifier la carte radio du récepteur** (voir le document E).
- Un code fixe peut être capté et rejoué. C'est une faiblesse du système CAME d'origine, pas de cette carte.
