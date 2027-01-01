// La carte sur PC : meme protocol.h que le firmware, meme ordre de demarrage qu'ESPHome. Entree et sortie : le « port USB ».
#include "simu.h"
#include "protocol.h"
#include <openthread/link.h>
#include <ctime>

int main(int argc, char **argv) {
  otSysInit(argc, argv);
  otInstance *ot = otInstanceInitSingle();
  otLinkModeConfig mode = {};  // appareil qui dort, comme la carte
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

  usb_pairing::Reader lecteur;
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
    printf("\n!THREAD %s\n", lecteur.reply);
    fflush(stdout);
    if (a == usb_pairing::Action::ERASE && !usb_pairing::erase(ot)) return 7;
    if (a == usb_pairing::Action::REPLY) continue;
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
