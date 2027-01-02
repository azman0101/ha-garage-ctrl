#!/usr/bin/env python3
"""Configuration gardee dans la carte (config.h) : bornes, memoire abimee, coupure a chaque octet ecrit, ordres USB. Demande g++."""
import pathlib
import re
import subprocess as sp
import tempfile

ICI = pathlib.Path(__file__).resolve().parents[1]
SRC = r'''#include <cassert>
#include <map>
#include <string>
#include <vector>
#include "config.h"
using namespace cfg;
using Bytes = std::vector<uint8_t>;
struct Coupure {};
struct Memoire {
  std::map<std::string, Bytes> m;
  long reste = -1;     // octets avant la coupure, -1 = jamais
  bool panne = false;  // ecriture refusee
  Read read(const char *k, void *p, size_t n) {
    auto i = m.find(k);
    if (i == m.end()) return Read::ABSENT;
    if (i->second.size() != n) return Read::BAD;
    memcpy(p, i->second.data(), n);
    return Read::OK;
  }
  bool write(const char *k, const void *p, size_t n) {  // le pire cas : ecriture sur place, octet par octet
    if (panne) return false;
    Bytes &b = m[k];
    b.resize(n);
    for (size_t i = 0; i < n; i++) {
      if (reste == 0) throw Coupure{};
      if (reste > 0) reste--;
      b[i] = ((const uint8_t *) p)[i];
    }
    return true;
  }
};
static const DoorConfig D = doors_default(came_pack(0xA1B2C4, 24), came_pack(0x123, 12));
static bool meme(const DoorConfig &a, const DoorConfig &b) { return !memcmp(&a, &b, sizeof a); }
static DoorConfig jamais() { assert(!"valeurs par defaut appliquees"); return D; }
static std::string signe(std::string s) {
  char b[10];
  snprintf(b, sizeof b, " %08X", (unsigned) crc32(s.data(), s.size()));
  return s + b;
}
int main() {
  {  // premier demarrage, puis relecture
    Memoire m;
    Doors<Memoire> a(m), b(m);
    a.load([] { return D; });
    assert(a.ready() && a.created() && a.boot(1) == 1 && a.boot(2) == 2 && a.active(1) && a.active(2) && !a.active(0) && !a.active(3));
    b.load(jamais);
    assert(b.ready() && !b.created() && meme(b.get(), D) && m.m["portes_a"] == m.m["portes_b"]);
  }
  // Coupure a chaque octet, en desactivant la porte 1 et en deplacant BOOT : ancienne configuration ou nouvelle, jamais un melange.
  long essais = 0, anciennes = 0, nouvelles = 0;
  for (int avant = 0; avant < 3; avant++)  // la copie en service alterne
    for (long coupe = 0;; coupe++) {
      Memoire m;
      Doors<Memoire> a(m);
      a.load([] { return D; });
      for (int i = 0; i < avant; i++) assert(a.set_boot(2, i % 2));
      DoorConfig old = a.get(), neuve = old;
      neuve.active = 2, neuve.boot[0] = 2;
      m.reste = coupe;
      bool coupee = false;
      try { a.save(neuve); } catch (Coupure &) { coupee = true; }
      m.reste = -1;
      Doors<Memoire> b(m), c(m);
      b.load(jamais);
      assert(b.ready() && (meme(b.get(), old) || meme(b.get(), neuve)));
      assert(m.m["portes_a"] == m.m["portes_b"]);  // remise a niveau
      // Puis une copie abimee : toujours la meme configuration.
      m.m["portes_a"][9] ^= 1;
      c.load(jamais);
      assert(meme(c.get(), b.get()));
      essais++;
      (meme(b.get(), old) ? anciennes : nouvelles)++;
      if (!coupee) break;
    }
  assert(anciennes && nouvelles);
  {  // porte desactivee, puis une copie perdue ou abimee : elle le reste
    for (const char *k : {"portes_a", "portes_b"})
      for (int cas = 0; cas < 3; cas++) {
        Memoire m;
        Doors<Memoire> a(m), b(m);
        a.load([] { return D; });
        assert(a.set_active(1, false));
        if (cas == 0) m.m.erase(k);
        if (cas == 1) m.m[k][12] ^= 0x40;
        if (cas == 2) m.m[k].pop_back();
        b.load(jamais);
        assert(b.ready() && !b.active(1) && b.active(2));
      }
  }
  // Rien de valide : tout est bloque, meme apres un redemarrage, jusqu'a RESET par USB.
  for (int cas = 0; cas < 4; cas++) {
    Memoire m;
    Doors<Memoire> a(m), b(m), c(m), d(m);
    a.load([] { return D; });
    m.m["portes_a"][0] ^= 1;
    if (cas == 0) m.m["portes_b"][20] ^= 1;
    if (cas == 1) m.m.erase("portes_b");
    if (cas == 2) m.m["portes_b"].clear();
    if (cas == 3) { Record<DoorConfig> r{}; r.data = D; r.data.boot[0] = 7; r.seal(DOORS_FORMAT); memcpy(m.m["portes_b"].data(), &r, sizeof r); }
    for (Doors<Memoire> *x : {&b, &c}) {
      x->load(jamais);
      assert(!x->ready() && !x->active(1) && !x->active(2) && !x->boot(1) && !x->boot(2));
      assert(!x->set_active(1, true) && !x->set_boot(1, 1));
      assert(!strcmp(x->usb("STATE"), "STATE blocked") && !strcmp(x->usb("SHOW"), "ERR blocked"));
      assert(!strcmp(x->usb(signe("SET 1 A1B2C4").c_str()), "ERR blocked"));
    }
    assert(!strcmp(c.usb(signe("RESET B1B2C4 C1B2C4").c_str()), "OK"));
    d.load(jamais);
    assert(d.ready() && d.active(1) && d.boot(2) == 2 && d.get().code[0] == came_pack(0xB1B2C4, 24));
  }
  {  // memoire en panne : rien ne change
    Memoire m;
    Doors<Memoire> a(m);
    a.load([] { return D; });
    m.panne = true;
    assert(!a.set_active(1, false) && a.active(1) && !a.set_boot(1, 2) && a.boot(1) == 1);
    Settings<Memoire> s(m);
    assert(!s.set(REPEATS, 10) && s[REPEATS] == 20);
  }
  {  // ordres USB
    Memoire m;
    Doors<Memoire> a(m);
    a.load([] { return D; });
    auto dit = [&](std::string l) { return std::string(a.usb(l.c_str())); };
    assert(dit("STATE") == "STATE ok 24 12" && dit("SHOW") == "CODES A1B2C4 123");
    assert(dit(signe("SET 2 00F")) == "OK" && dit("SHOW") == "CODES A1B2C4 00F");
    assert(dit(signe("SET 1 0000F4")) == "OK" && dit("SHOW") == "CODES 0000F4 00F");
    assert(dit(signe("SET 1 00F")) == "ERR same");
    for (const char *l : {"SET 1 000", "SET 1 000000", "SET 1 12", "SET 1 1234", "SET 1 1234567", "SET 1 12G", "SET 1 -12", "SET 1  12", "SET 1 0x1", "SET 1 123 ", "RESET 123", "RESET 123 12", "RESET 123 456 789"})
      assert(dit(signe(l)) == "ERR code");
    assert(dit(signe("RESET 123 123")) == "ERR same");
    assert(dit(signe("SET 3 123")) == "ERR command" && dit(signe("SET 0 123")) == "ERR command" && dit(signe("SET 12 123")) == "ERR command");
    for (const char *l : {"SET 1 A1B2C4", "SET 1 A1B2C4 00000000", "SET ", "RESET ", "SET 1 A1B2C4 "}) assert(dit(l) == "ERR transfer");
    assert(dit("") == "ERR command" && dit("EFFACE") == "ERR command" && dit("state") == "ERR command");
    assert(dit("SHOW") == "CODES 0000F4 00F");
    a.set_active(2, false);
    assert(dit(signe("SET 2 ABC")) == "OK" && !a.active(2));  // un nouveau code ne reactive pas la porte
  }
  {  // reglages : bornes, combinaisons, relecture
    Memoire m;
    Settings<Memoire> s(m);
    s.load();
    for (int k = 0; k < KEYS; k++) {
      Bound b = BOUNDS[k];
      assert(s[(Key) k] == b.def && b.min <= b.def && b.def <= b.max);
      assert(!s.set((Key) k, b.min - 1) && !s.set((Key) k, b.max + 1) && !s.set((Key) k, 65536 + b.def) && s[(Key) k] == b.def);
      for (int v : {b.min, b.max}) {
        assert(s.set((Key) k, v));
        Settings<Memoire> t(m);
        t.load();
        assert(t[(Key) k] == v);
      }
      assert(s.reset());
    }
    for (int r = 0; r <= 2; r++)
      for (int a = 2; a <= 5; a++) {
        assert(s.reset() && s.set(REACTIVITY, r));
        assert(s.set(AGE_S, a) == (a >= MIN_AGE_S[r]));
        assert(s.reset() && s.set(AGE_S, a));
        assert(s.set(REACTIVITY, r) == (a >= MIN_AGE_S[r]));
      }
    // Chaque bit abime : toutes les valeurs restent dans les bornes.
    assert(s.reset() && s.set(AGE_S, 2));
    Bytes bon = m.m["reglages"];
    for (size_t i = 0; i < bon.size() * 8; i++) {
      m.m["reglages"] = bon;
      m.m["reglages"][i / 8] ^= 1 << i % 8;
      Settings<Memoire> t(m);
      t.load();
      assert(t[AGE_S] == 5);
    }
    Record<Values> r{};  // somme juste, valeurs impossibles : seules celles-la reprennent leur defaut
    for (int k = 0; k < KEYS; k++) r.data.v[k] = BOUNDS[k].max;
    r.data.v[AGE_S] = 60, r.data.v[REPEATS] = 400;
    r.seal(SETTINGS_FORMAT);
    memcpy(m.m["reglages"].data(), &r, sizeof r);
    s.load();
    assert(s[AGE_S] == 5 && s[REPEATS] == 20 && s[REACTIVITY] == 2 && s[UPDATE_MIN] == 60);
    r.data.v[AGE_S] = 2;  // combinaison interdite
    r.seal(SETTINGS_FORMAT);
    memcpy(m.m["reglages"].data(), &r, sizeof r);
    s.load();
    assert(s[AGE_S] == 5 && s[REACTIVITY] == 2);
  }
  // Duree maximale d'une emission.
  for (int bits : {12, 24})
    for (uint32_t code : {0u, came_mask(bits)}) {
      came_seg_t seg[CAME_MAX_SEG];
      uint32_t us = 0;
      for (size_t i = 0, n = came_encode(code, bits, seg); i < n; i++) us += seg[i].us;
      assert(us * BOUNDS[REPEATS].max <= 2000000);
    }
  assert(BOUNDS[REPEATS].max == CAME_MAX_REPEATS && BOUNDS[AGE_S].max == 5);
  for (int k = 0; k < KEYS; k++) printf("%d %d\n", BOUNDS[k].min, BOUNDS[k].max);
  fprintf(stderr, "%ld coupures : %ld fois l'ancienne configuration, %ld fois la nouvelle\n", essais, anciennes, nouvelles);
}'''
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    (t/'m.cpp').write_text(SRC)
    sp.run(['g++', '-std=c++20', '-g', '-fsanitize=address,undefined', '-Wall', '-Wextra', '-Werror', '-I', ICI, t/'m.cpp', '-o', t/'m'], check=True)
    bornes = [tuple(map(int, l.split())) for l in sp.run([t/'m'], stdout=sp.PIPE, text=True, check=True).stdout.splitlines()]

# Home Assistant propose les memes bornes que la carte.
cles = re.search(r'enum Key[^{]*\{([^}]*)KEYS', (ICI/'config.h').read_text())[1].replace(',', ' ').split()
yaml = (ICI/'settings.yaml').read_text()
vus = {}
for bloc in re.split(r'^  - platform: template$', yaml, flags=re.M):
    k = re.search(r'return cfg::(\w+);', bloc)
    if not k: continue
    if m := re.search(r'min_value: (\d+)\n *max_value: (\d+)', bloc): vus[k[1]] = (int(m[1]), int(m[2]))
    elif m := re.search(r'options: \[(.*?)\]', bloc): vus[k[1]] = (0, m[1].count('", "'))
    else: vus[k[1]] = (0, 1)
assert vus == dict(zip(cles, bornes)), (vus, dict(zip(cles, bornes)))
print('tout est bon')
