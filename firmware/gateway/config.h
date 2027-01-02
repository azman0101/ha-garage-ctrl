// Configuration gardee dans la carte : reglages, et configuration de commande (codes, portes actives, gestes BOOT).
// C++ pur, sans ESPHome : teste sur PC, coupure a chaque octet comprise (test/test_config.py).
// Aucun code de porte ne passe par le journal ni par Home Assistant.
#pragma once
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "came.h"

namespace cfg {

enum class Read : uint8_t { OK, ABSENT, BAD };
// Une memoire S fournit : Read read(const char *cle, void *p, size_t n) et bool write(const char *cle, const void *p, size_t n).

inline uint32_t crc32(const void *data, size_t n) {
  const uint8_t *p = static_cast<const uint8_t *>(data);
  uint32_t c = ~0u;
  while (n--) {
    c ^= *p++;
    for (int i = 0; i < 8; i++) c = (c >> 1) ^ (0xEDB88320u & -(c & 1));
  }
  return ~c;
}

template<class T> struct Record {
  uint32_t format, seq;
  T data;
  uint32_t sum;
  void seal(uint32_t f) { format = f; sum = crc32(this, offsetof(Record, sum)); }
  bool ok(uint32_t f) const { return format == f && sum == crc32(this, offsetof(Record, sum)); }
};

template<class S, class T> Read read_record(S &s, const char *key, uint32_t format, Record<T> &r) {
  Read e = s.read(key, &r, sizeof r);
  return e == Read::OK && !r.ok(format) ? Read::BAD : e;
}
// Ecrit, puis relit : une ecriture non confirmee ne compte pas.
template<class S, class T> bool write_record(S &s, const char *key, uint32_t format, Record<T> r) {
  r.seal(format);
  Record<T> back;
  return s.write(key, &r, sizeof r) && read_record(s, key, format, back) == Read::OK && !memcmp(&r, &back, sizeof r);
}

// --- Reglages sans danger : une valeur abimee reprend son defaut.
enum Key : uint8_t { AGE_S, REACTIVITY, REPEATS, THREAD_DBM, LED_ON, SHOW_S, UPDATE_MIN, REBOOT_H, LOG_LEVEL, KEYS };
struct Bound { int16_t min, max, def; };
inline constexpr Bound BOUNDS[KEYS] = {
    {2, 5, 5},       // AGE_S : 5 s est un plafond de securite, a ne pas relever
    {0, 2, 0},       // REACTIVITY : 0 = ecoute continue, sinon reveil en secondes
    {5, 40, 20},     // REPEATS : 40 trames de 24 bits durent 1,91 s, sous les 2 s permises
    {0, 10, 9},      // THREAD_DBM
    {0, 1, 1},       // LED_ON
    {10, 600, 120},  // SHOW_S
    {5, 60, 15},     // UPDATE_MIN
    {0, 24, 1},      // REBOOT_H : 0 = jamais
    {0, 3, 2},       // LOG_LEVEL : erreurs, alertes, infos, debogage
};
// Le ticket et l'ordre attendent chacun un reveil : sous ces ages, presque tout serait refuse.
inline constexpr int16_t MIN_AGE_S[3] = {2, 3, 5};
inline constexpr uint32_t SETTINGS_FORMAT = 0x52474C31;

struct Values { int16_t v[KEYS]; };

template<class S> class Settings {
 public:
  explicit Settings(S &s) : store_(s) { this->defaults_(); }
  int operator[](Key k) const { return this->now_.v[k]; }
  void load() {
    Record<Values> r{};
    this->defaults_();
    if (read_record(this->store_, "reglages", SETTINGS_FORMAT, r) != Read::OK) return;
    for (int k = 0; k < KEYS; k++)
      if (in_(k, r.data.v[k])) this->now_.v[k] = r.data.v[k];
    int16_t least = MIN_AGE_S[this->now_.v[REACTIVITY]];
    if (this->now_.v[AGE_S] < least) this->now_.v[AGE_S] = least;
  }
  // Refuse une valeur ou une combinaison interdite : rien ne change.
  bool set(Key k, int value) {
    Values n = this->now_;
    if (!in_(k, value)) return false;
    n.v[k] = value;
    if (n.v[AGE_S] < MIN_AGE_S[n.v[REACTIVITY]]) return false;
    return this->keep_(n);
  }
  bool reset() {
    Values n;
    for (int k = 0; k < KEYS; k++) n.v[k] = BOUNDS[k].def;
    return this->keep_(n);
  }

 protected:
  static bool in_(int k, int v) { return v >= BOUNDS[k].min && v <= BOUNDS[k].max; }
  void defaults_() { for (int k = 0; k < KEYS; k++) this->now_.v[k] = BOUNDS[k].def; }
  bool keep_(const Values &n) {
    Record<Values> r{};
    r.data = n;
    if (!write_record(this->store_, "reglages", SETTINGS_FORMAT, r)) return false;
    this->now_ = n;
    return true;
  }
  S &store_;
  Values now_;
};

// --- Configuration de commande : jamais de retour silencieux aux valeurs par defaut.
struct DoorConfig {
  uint32_t code[2];  // came_pack
  uint8_t active;    // bit 0 = porte 1, bit 1 = porte 2
  uint8_t boot[2];   // porte commandee par 1 appui, 2 appuis. 0 = rien
  uint8_t spare;
};
inline constexpr uint32_t DOORS_FORMAT = 0x50544C31;

inline bool code_ok(uint32_t packed) {
  int bits = packed >> 24;
  uint32_t code = packed & 0xFFFFFF;
  return (bits == 12 || bits == 24) && code && !(code & ~came_mask(bits));
}
inline bool doors_ok(const DoorConfig &d) {
  return code_ok(d.code[0]) && code_ok(d.code[1]) && d.code[0] != d.code[1] && d.active <= 3 && d.boot[0] <= 2 && d.boot[1] <= 2;
}
inline DoorConfig doors_default(uint32_t code1, uint32_t code2) { return {{code1, code2}, 3, {1, 2}, 0}; }

template<class S> class Doors {
 public:
  explicit Doors(S &s) : store_(s) {}
  // Deux copies. Sans copie valide, la carte reste bloquee, sauf si la memoire est vide : premier demarrage.
  template<class F> void load(F &&first) {
    Record<DoorConfig> r[2]{};
    Read e[2];
    for (int i = 0; i < 2; i++) {
      e[i] = read_record(this->store_, KEY[i], DOORS_FORMAT, r[i]);
      if (e[i] == Read::OK && !doors_ok(r[i].data)) e[i] = Read::BAD;
    }
    this->ready_ = false;
    bool ok0 = e[0] == Read::OK, ok1 = e[1] == Read::OK;
    if (!ok0 && !ok1) {
      if (e[0] == Read::ABSENT && e[1] == Read::ABSENT) this->created_ = this->save(first());
      return;
    }
    this->slot_ = ok0 && ok1 ? (int32_t) (r[1].seq - r[0].seq) > 0 : ok1;
    this->now_ = r[this->slot_];
    this->ready_ = true;
    // Remet l'autre copie a niveau : sinon elle pourrait un jour reactiver une porte desactivee.
    if (!(ok0 && ok1) || r[0].seq != r[1].seq) write_record(this->store_, KEY[1 - this->slot_], DOORS_FORMAT, this->now_);
  }
  // Ecrit d'abord la copie qui ne sert pas. Une coupure laisse l'ancienne configuration ou la nouvelle.
  bool save(const DoorConfig &d) {
    if (!doors_ok(d)) return false;
    Record<DoorConfig> r{};
    r.seq = this->now_.seq + 1;
    r.data = d;
    if (!write_record(this->store_, KEY[1 - this->slot_], DOORS_FORMAT, r)) return false;
    this->now_ = r;
    this->ready_ = true;
    write_record(this->store_, KEY[this->slot_], DOORS_FORMAT, r);
    this->slot_ = 1 - this->slot_;
    return true;
  }
  bool ready() const { return this->ready_; }
  bool created() const { return this->created_; }
  const DoorConfig &get() const { return this->now_.data; }
  bool active(int door) const { return this->ready_ && (door == 1 || door == 2) && (this->now_.data.active >> (door - 1) & 1); }
  bool set_active(int door, bool on) {
    DoorConfig d = this->now_.data;
    d.active = on ? d.active | 1 << (door - 1) : d.active & ~(1 << (door - 1));
    return this->ready_ && this->save(d);
  }
  int boot(int presses) const { return this->ready_ ? this->now_.data.boot[presses - 1] : 0; }
  bool set_boot(int presses, int door) {
    DoorConfig d = this->now_.data;
    d.boot[presses - 1] = door;
    return this->ready_ && door >= 0 && door <= 2 && this->save(d);
  }

  // Ordres recus par USB seulement (portes.py). Le texte rendu part sur l'USB, jamais dans le journal.
  //   STATE | SHOW | SET <porte> <code> <crc32> | RESET <code 1> <code 2> <crc32>
  const char *usb(const char *line) {
    static char out[64];
    if (!strcmp(line, "STATE")) {
      const DoorConfig &d = this->now_.data;
      if (!this->ready_) return "STATE blocked";
      snprintf(out, sizeof out, "STATE ok %d %d", (int) (d.code[0] >> 24), (int) (d.code[1] >> 24));
      return out;
    }
    if (!strcmp(line, "SHOW")) {
      const uint32_t *c = this->now_.data.code;
      if (!this->ready_) return "ERR blocked";
      int n = snprintf(out, sizeof out, c[0] >> 24 == 24 ? "CODES %06X" : "CODES %03X", (unsigned) (c[0] & 0xFFFFFF));
      snprintf(out + n, sizeof out - n, c[1] >> 24 == 24 ? " %06X" : " %03X", (unsigned) (c[1] & 0xFFFFFF));
      return out;
    }
    bool set = !strncmp(line, "SET ", 4);
    if (!set && strncmp(line, "RESET ", 6)) return "ERR command";
    const char *sum = strrchr(line, ' ');
    if (strlen(sum + 1) != 8 || strtoul(sum + 1, nullptr, 16) != crc32(line, sum - line)) return "ERR transfer";
    const char *p = line + (set ? 4 : 6);
    DoorConfig d = this->now_.data;
    int door = 0;
    if (set) {
      if (!this->ready_) return "ERR blocked";
      door = p[0] - '0';
      if ((door != 1 && door != 2) || p[1] != ' ') return "ERR command";
      if (parse_(p + 2, d.code[door - 1]) != sum) return "ERR code";
    } else {
      d = doors_default(0, 0);
      const char *q = parse_(p, d.code[0]);
      if (!q || q == sum || parse_(q + 1, d.code[1]) != sum) return "ERR code";
    }
    if (d.code[0] == d.code[1]) return "ERR same";
    return this->save(d) ? "OK" : "ERR store";
  }

 protected:
  static constexpr const char *KEY[2] = {"portes_a", "portes_b"};
  // 3 chiffres hexa = 12 bits, 6 = 24 bits. Rend la fin du code, ou nullptr.
  static const char *parse_(const char *p, uint32_t &out) {
    uint32_t v = 0;
    int n = 0;
    for (; n < 7 && ((*p >= '0' && *p <= '9') || (*p >= 'A' && *p <= 'F')); p++, n++) v = v << 4 | (*p <= '9' ? *p - '0' : *p - 'A' + 10);
    if ((n != 3 && n != 6) || *p != ' ') return nullptr;
    out = came_pack(v, n * 4);
    return code_ok(out) ? p : nullptr;
  }
  S &store_;
  Record<DoorConfig> now_{};
  int slot_{1};
  bool ready_{false}, created_{false};
};

}  // namespace cfg
