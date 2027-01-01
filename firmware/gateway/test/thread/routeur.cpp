// Un routeur Thread sur PC. Cree un reseau fictif, l'affiche (reseau de test, tire au hasard), puis signale tout changement.
#include "simu.h"
#include <openthread/dataset_ftd.h>
#include <openthread/thread_ftd.h>

static void ecrire(const char *nom, otInstance *ot) {
  otOperationalDatasetTlvs t;
  if (otDatasetGetActiveTlvs(ot, &t) != OT_ERROR_NONE) exit(8);
  printf("%s ", nom);
  for (int i = 0; i < t.mLength; i++) printf("%02x", t.mTlvs[i]);
  puts("");
  fflush(stdout);
}
int main(int argc, char **argv) {
  otSysInit(argc, argv);
  otInstance *ot = otInstanceInitSingle();
  otOperationalDataset d;
  if (otDatasetCreateNewNetwork(ot, &d) != OT_ERROR_NONE) return 8;
  d.mActiveTimestamp.mSeconds = atoi(argv[argc - 1]);  // le routeur 2 a le reseau le plus recent
  if (otDatasetSetActive(ot, &d) != OT_ERROR_NONE) return 8;
  otIp6SetEnabled(ot, true);
  otThreadSetEnabled(ot, true);
  ecrire("RESEAU", ot);
  otSetStateChangedCallback(ot, [](otChangedFlags f, void *o) {
    if (f & OT_CHANGED_ACTIVE_DATASET) ecrire("CHANGE", (otInstance *) o);
  }, ot);
  int enfants = -1, role = -1;
  for (;;) {
    if (tour(ot, 0)) return 0;  // fin du test : entree fermee
    int n = 0;
    otChildInfo c;
    for (int i = 0; i < 8; i++) n += otThreadGetChildInfoByIndex(ot, i, &c) == OT_ERROR_NONE && c.mTimeout;
    if (n == enfants && role == otThreadGetDeviceRole(ot)) continue;
    enfants = n;
    role = otThreadGetDeviceRole(ot);
    printf("ENFANTS %d ROLE %s\n", n, otThreadDeviceRoleToString((otDeviceRole) role));
    fflush(stdout);
  }
}
