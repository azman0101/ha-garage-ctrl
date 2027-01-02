// Refus des ordres en retard. La carte ne depend que de came_order_ok : teste sur PC (test/test_order.py).
#pragma once
#include <cstdint>

struct came_ticket_t {
  uint32_t value;   // 0 = aucun ticket
  uint32_t issued;  // ms, horloge de la carte
};
inline came_ticket_t came_tickets[2];  // un par porte

// Demander un ticket annule le precedent.
static inline uint32_t came_ticket_new(came_ticket_t &t, uint32_t random, uint32_t now) {
  t.value = (random & 0x7FFFFFFF) | 1;  // entier positif pour Home Assistant, jamais 0
  t.issued = now;
  return t.value;
}

// ha_ms : temps mesure par Home Assistant entre l'appui et l'envoi de cet ordre.
// Le ticket a ete cree entre les deux : ha_ms + age du ticket >= age reel de l'appui.
// Chaque duree vient d'une seule horloge : pas d'heure a synchroniser.
static inline bool came_order_ok(came_ticket_t &t, int32_t value, int32_t ha_ms, uint32_t now, uint32_t max_ms) {
  if (!t.value || value < 0 || (uint32_t) value != t.value) return false;
  t.value = 0;  // usage unique, meme si l'ordre est refuse
  uint32_t age = now - t.issued;
  return age <= max_ms && (uint32_t) ha_ms <= max_ms - age;  // negatif : devient enorme, donc refuse
}
