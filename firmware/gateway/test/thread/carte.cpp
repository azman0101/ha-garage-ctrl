// La carte sur PC : meme protocol.h que le firmware, meme ordre de demarrage qu'ESPHome. Entree et sortie : le « port USB ».
#include "simu.h"
#include "protocol.h"
#include "../../config.h"
#include <openthread/link.h>
#include <ctime>

// Memoire des portes : un fichier par cle, comme la flash.
struct Fichiers {
  cfg::Read read(const char *k, void *p, size_t n) {
    FILE *f = fopen(k, "rb");
    if (!f) return cfg::Read::ABSENT;
    bool ok = fread(p, 1, n, f) == n;
    fclose(f);
    return ok ? cfg::Read::OK : cfg::Read::BAD;
  }
  bool write(const char *k, const void *p, size_t n) {
    FILE *f = fopen(k, "wb");
    if (!f) return false;
    bool ok = fwrite(p, 1, n, f) == n;
    return fclose(f) == 0 && ok;
  }
} fichiers;
cfg::Doors<Fichiers> portes(fichiers);

int main(int argc, char **argv) {
  otSysInit(argc, argv);
  otInstance *ot = otInstanceInitSingle();
  otLinkModeConfig mode = {};  // reactivite lente : le cas le plus difficile pour l'appairage
  otThreadSetLinkMode(ot, mode);
  otLinkSetPollPeriod(ot, 200);
  otOperationalDatasetTlvs d = {};
  if (otDatasetGetActiveTlvs(ot, &d) != OT_ERROR_NONE) {  // comme esp_openthread_auto_start() sans reseau enregistre
    otOperationalDataset n = {};
    n.mActiveTimestamp.mSeconds = 1;
    n.mChannel = 15;
    n.mPanId = 0xFFFE - 1;
    memcpy(n.mExtendedPanId.m8, usb_pairing::EMPTY, 8);
    n.mComponents.mIsActiveTimestampPresent = n.mComponents.mIsChannelPresent = n.mComponents.mIsPanIdPresent =
        n.mComponents.mIsExtendedPanIdPresent = n.mComponents.mIsNetworkKeyPresent = true;
    if (otDatasetSetActive(ot, &n) != OT_ERROR_NONE) return 8;
  }
  otIp6SetEnabled(ot, true);
  otThreadSetEnabled(ot, true);
  usb_pairing::start(ot);

  portes.load([] { return cfg::doors_default(came_pack(0xA1B2C4, 24), came_pack(0xD1E2F4, 24)); });
  usb_pairing::Reader lecteur;
  lecteur.doors = [](const char *l) { return portes.usb(l); };
  int role = -1;
  for (;;) {
    bool lire = tour(ot, 0);
    if (role != otThreadGetDeviceRole(ot)) {  // du journal au milieu des reponses, comme ESPHome
      role = otThreadGetDeviceRole(ot);
      printf("[I][openthread:001]: role %s\n", otThreadDeviceRoleToString((otDeviceRole) role));
      fflush(stdout);
    }
    uint8_t c;
    if (!lire) continue;
    if (read(0, &c, 1) != 1) { usleep(10000); continue; }  // cable debranche
    auto a = lecteur.feed(c, ot);
    if (a == usb_pairing::Action::NONE) continue;
    printf("\n!%s %s\n", a == usb_pairing::Action::DOORS ? "DOORS" : "THREAD", lecteur.reply);
    fflush(stdout);
    if (a == usb_pairing::Action::ERASE && !usb_pairing::erase(ot)) return 7;
    if (a == usb_pairing::Action::REPLY || a == usb_pairing::Action::DOORS) continue;
    const char *ms = getenv("DELAI_REDEMARRAGE");
    timespec t0, t;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    do {
      tour(ot, -1);
      clock_gettime(CLOCK_MONOTONIC, &t);
    } while ((t.tv_sec - t0.tv_sec) * 1000 + (t.tv_nsec - t0.tv_nsec) / 1000000 < (ms ? atoi(ms) : 500));
    return 3;  // redemarrage, fait par le test
  }
}
