// Appairage Thread par USB, et relais des ordres « !DOORS » vers la configuration des portes. Ne depend que d'OpenThread : teste sur PC avec sa radio simulee (test/thread/).
// Le reseau recu n'est jamais renvoye ni ecrit dans le journal, meme en cas d'erreur.
#pragma once
#include <openthread/dataset.h>
#include <openthread/instance.h>
#include <openthread/thread.h>
#include <cstdint>
#include <cstring>

namespace usb_pairing {

// Reseau inscrit dans le firmware : signifie « aucun reseau ». Cle publique, donc jamais utilise.
static constexpr uint8_t EMPTY[8] = {0xCA, 0x3E, 0, 0, 0, 0, 0, 0};

enum class Action : uint8_t { NONE, REPLY, REBOOT, ERASE, DOORS };

inline bool has_network(otInstance *ot) {
  otExtendedPanId id;
  otOperationalDataset d;
  if (otDatasetGetActive(ot, &d) != OT_ERROR_NONE || !d.mComponents.mIsExtendedPanIdPresent) return false;
  id = d.mExtendedPanId;
  memset(&d, 0, sizeof d);
  return memcmp(id.m8, EMPTY, 8) != 0;
}

// Au demarrage : sans reseau enregistre, rien a chercher, la radio reste coupee.
inline void start(otInstance *ot) {
  if (!has_network(ot)) otThreadSetEnabled(ot, false);
}

inline const char *state(otInstance *ot) {
  if (!has_network(ot)) return "STATE none";
  return otThreadGetDeviceRole(ot) >= OT_DEVICE_ROLE_CHILD ? "STATE connected" : "STATE searching";
}

inline uint32_t crc32(const uint8_t *p, size_t n) {
  uint32_t c = ~0u;
  while (n--) {
    c ^= *p++;
    for (int i = 0; i < 8; i++) c = (c >> 1) ^ (0xEDB88320u & -(c & 1));
  }
  return ~c;
}

// Enregistre le reseau a la place de l'ancien, puis le relit.
inline const char *store(otInstance *ot, const otOperationalDatasetTlvs &n) {
  if (!otDatasetIsValid(&n, true)) return "ERR invalid";
  // D'abord quitter l'ancien reseau : au bout de 5 s, une carte connectee lui enverrait le nouveau.
  if (otThreadSetEnabled(ot, false) != OT_ERROR_NONE) return "ERR store";
  otOperationalDatasetTlvs none = {}, back = {};
  otDatasetSetPendingTlvs(ot, &none);  // un changement deja programme ne doit pas effacer celui-ci
  bool ok = otDatasetSetActiveTlvs(ot, &n) == OT_ERROR_NONE && otDatasetGetActiveTlvs(ot, &back) == OT_ERROR_NONE &&
            back.mLength == n.mLength && otDatasetIsValid(&back, true) && has_network(ot);
  memset(&back, 0, sizeof back);
  return ok ? "OK" : "ERR store";
}

// Efface le reseau et les cles. Les codes des portes sont ailleurs et restent en place.
inline bool erase(otInstance *ot) {
  return otThreadSetEnabled(ot, false) == OT_ERROR_NONE && otInstanceErasePersistentInfo(ot) == OT_ERROR_NONE;
}

// Lit les ordres « !THREAD STATE », « !THREAD ERASE » et « !THREAD SET <hexa> <crc32> », un par ligne.
class Reader {
 public:
  const char *reply{nullptr};
  const char *(*doors)(const char *){nullptr};  // recoit la ligne sans « !DOORS », rend la reponse

  Action feed(uint8_t c, otInstance *ot) {
    if (c != '\n' && c != '\r') {
      if (this->len_ < sizeof this->line_ - 1) this->line_[this->len_++] = c;
      else this->overflow_ = true;
      return Action::NONE;
    }
    this->line_[this->len_] = 0;
    Action a = this->overflow_ ? Action::NONE : this->run_(ot);
    this->wipe();
    return a;
  }
  void wipe() {
    volatile char *p = this->line_;  // volatile : le compilateur garde l'effacement
    for (size_t i = 0; i < sizeof this->line_; i++) p[i] = 0;
    this->len_ = 0;
    this->overflow_ = false;
  }
  bool pending() const { return this->len_ != 0 || this->overflow_; }

 protected:
  static int digit_(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    c |= 0x20;
    return c >= 'a' && c <= 'f' ? c - 'a' + 10 : -1;
  }
  Action run_(otInstance *ot) {
    if (this->doors && !strncmp(this->line_, "!DOORS ", 7)) return this->reply = this->doors(this->line_ + 7), Action::DOORS;
    if (strncmp(this->line_, "!THREAD ", 8) != 0) return Action::NONE;
    const char *p = this->line_ + 8;
    if (!strcmp(p, "STATE")) return this->reply = state(ot), Action::REPLY;
    if (!strcmp(p, "ERASE")) return this->reply = "OK", Action::ERASE;
    if (strncmp(p, "SET ", 4) != 0) return this->reply = "ERR command", Action::REPLY;
    p += 4;
    otOperationalDatasetTlvs d = {};
    bool ok = true;
    size_t n = 0;
    for (; ok && *p && *p != ' '; p += 2) {
      int h = digit_(p[0]), l = h < 0 ? -1 : digit_(p[1]);
      ok = l >= 0 && n < sizeof d.mTlvs;
      if (ok) d.mTlvs[n++] = h << 4 | l;
    }
    d.mLength = n;
    uint32_t sum = 0;
    int digits = 0;
    if (ok && *p == ' ')
      for (p++; digit_(*p) >= 0 && digits < 9; p++, digits++) sum = sum << 4 | digit_(*p);
    if (!ok || !n || digits != 8 || *p || sum != crc32(d.mTlvs, n)) this->reply = "ERR transfer";
    else this->reply = store(ot, d);
    memset(&d, 0, sizeof d);
    return strcmp(this->reply, "OK") ? Action::REPLY : Action::REBOOT;
  }

  char line_[8 + 4 + 2 * 254 + 1 + 8 + 1]{};
  size_t len_{0};
  bool overflow_{false};
};

}  // namespace usb_pairing
