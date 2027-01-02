// Motifs de la LED de statut. Sans dependance : teste sur PC (test/test_led.py).
#pragma once
#include <cstdint>

enum LedMotif : int { LED_SEARCH, LED_OK, LED_REFUSED, LED_CONFIG, LED_UPDATE, LED_COUNT };

// Duree de l'etape i en ms : paire = allumee, impaire = eteinte. 0 = fin du motif.
static inline uint16_t led_step(int motif, int i) {
  switch (motif) {
    case LED_SEARCH: return i < 2 ? (i ? 900 : 100) : 0;   // un eclat par seconde
    case LED_OK: return i < 1 ? 2000 : 0;                  // allumee 2 s
    case LED_REFUSED: return i < 20 ? 100 : 0;             // scintille 2 s
    case LED_CONFIG: return i < 4 ? (i == 3 ? 1550 : i == 1 ? 250 : 100) : 0;  // deux eclats, pause : portes a reconfigurer
    case LED_UPDATE: return i < 2 ? (i ? 100 : 900) : 0;   // allumee, brefs creux
  }
  return 0;
}

// Ce qui compte le plus d'abord.
static inline int led_status(bool update, bool blocked, bool linked) {
  return update ? LED_UPDATE : blocked ? LED_CONFIG : linked ? LED_OK : LED_SEARCH;
}
