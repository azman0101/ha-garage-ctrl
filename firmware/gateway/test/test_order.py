#!/usr/bin/env python3
"""order.h sur PC : age limite, usage unique, redemarrage, passage a zero de millis()."""
import os, subprocess as sp, tempfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = r'''
#undef NDEBUG
#include <cassert>
#include <cstdio>
#include "order.h"
const uint32_t MAX = 5000;
// Appui dont le ticket est cree a t0, avec ha_ms mesures par Home Assistant, recu wait ms plus tard.
bool order(uint32_t t0, int32_t ha_ms, uint32_t wait) {
  came_ticket_t t{};
  uint32_t v = came_ticket_new(t, 12345678, t0);
  return came_order_ok(t, v, ha_ms, t0 + wait, MAX);
}
int main() {
  assert(order(1000, 1200, 1200));                              // normal
  assert(order(1000, 2000, 3000) && !order(1000, 2000, 3001));  // limite exacte de la somme
  assert(!order(1000, 60000, 10));                              // retard avant le ticket
  assert(!order(1000, 10, 60000));                              // retard apres le ticket
  assert(!order(1000, -1, 10));                                 // horloge de Home Assistant reculee
  assert(!order(1000, 0x7FFFFFFF, 0xFFFFFFFF));                 // pas de debordement
  assert(order(0xFFFFFF00u, 100, 1000));                        // millis() repasse par zero
  came_ticket_t t{};
  assert(!came_order_ok(t, 0, 0, 0, MAX));                      // apres un redemarrage : aucun ticket
  uint32_t a = came_ticket_new(t, 0xFFFFFFFF, 0);
  assert((int32_t) a > 0);
  assert(came_order_ok(t, a, 0, 1, MAX) && !came_order_ok(t, a, 0, 1, MAX));  // usage unique
  a = came_ticket_new(t, 10, 0);
  uint32_t b = came_ticket_new(t, 20, 1);
  assert(!came_order_ok(t, a, 0, 2, MAX) && came_order_ok(t, b, 0, 2, MAX));  // un vieux ticket ne consomme pas le nouveau
  b = came_ticket_new(t, 30, 0);
  assert(!came_order_ok(t, b, 9999, 1, MAX) && !came_order_ok(t, b, 0, 1, MAX));  // refuse = consomme
  puts("tout est bon");
}'''
with tempfile.TemporaryDirectory() as T:
    open(T + '/m.cpp', 'w').write(SRC)
    sp.run(['g++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-I', H, T + '/m.cpp', '-o', T + '/m'], check=True)
    sp.run([T + '/m'], check=True)
