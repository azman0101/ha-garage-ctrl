---
name: verifier-firmware
description: Vérifie le firmware de la passerelle en marche, sans carte - vrai Home Assistant piloté par son API web, firmware compilé pour PC, réveils Thread imités. À utiliser pour /verify, ou après un changement du firmware, du bouton BOOT, des ordres ou de garage.yaml.
---

# Vérifier le firmware en marche

Depuis la racine du dépôt, avec Python 3.14 pour Home Assistant :

```bash
uvx --from esphome==2026.12.3 esphome compile firmware/gateway/test/host.yaml
uv venv -p 3.14 /tmp/ha && uv pip install -p /tmp/ha/bin/python homeassistant==2026.12.4 uv
/tmp/ha/bin/python .claude/skills/verifier-firmware/scripts/pilote.py gestes     # BOOT, boutons, réglages, ticket inventé
/tmp/ha/bin/python .claude/skills/verifier-firmware/scripts/pilote.py ordres 2   # script de la doc F, réveil de 2 s. Sans nombre : écoute permanente
/tmp/ha/bin/python .claude/skills/verifier-firmware/scripts/pilote.py secrets    # compte standard, et recherche des codes dans la base, les journaux et le diagnostic
```

- `ordres` lance le script de la [doc F](../../../hardware/docs/F-mesures-prototype.md#réveil-thread--1-2-ou-3-s) avec 12 ordres et des pauses plus courtes.
- Bornes, redémarrages et mémoire abîmée : `test/e2e.py`, `test/test_led.py` et `test/test_config.py`, décrits dans le [guide](../../../firmware/gateway/README.md#vérifier-sur-pc). Les lancer aussi.
- Une exécution à la fois : les ports 8123, 16053 et 16054 sont fixes. Le premier démarrage télécharge des paquets.
- Un `button.porte_1` absent signifie que Home Assistant a démarré en mode de secours : lire `sortie.txt`, dans le dossier affiché.
- Le relais suppose un réseau parfait et l'émission est simulée. **Ne jamais présenter le résultat comme mesuré sur une carte.**
