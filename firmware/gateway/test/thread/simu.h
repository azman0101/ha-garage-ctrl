#pragma once
#include <openthread/dataset.h>
#include <openthread/instance.h>
#include <openthread/ip6.h>
#include <openthread/tasklet.h>
#include <openthread/thread.h>
#include <openthread-system.h>
#include <sys/select.h>
#include <setjmp.h>
#include <unistd.h>
#include <cstdio>
#include <cstdlib>
extern "C" {
void otSysUpdateEvents(otInstance *, int *, fd_set *, fd_set *, fd_set *, timeval *);
void otSysProcessEvents(otInstance *, const fd_set *, const fd_set *, const fd_set *);
void otPlatUartReceived(const uint8_t *, uint16_t) {}
void otPlatUartSendDone() {}
jmp_buf gResetJump;
}
// Un tour d'OpenThread ; vrai si fd a des octets a lire.
static bool tour(otInstance *ot, int fd) {
  otTaskletsProcess(ot);
  fd_set r, w, e;
  FD_ZERO(&r); FD_ZERO(&w); FD_ZERO(&e);
  int max = fd;
  timeval t;
  otSysUpdateEvents(ot, &max, &r, &w, &e, &t);
  if (fd >= 0) FD_SET(fd, &r);
  if (max < fd) max = fd;
  if (t.tv_sec) t = {0, 200000};
  if (select(max + 1, &r, &w, &e, &t) < 0) {  // interrompu par l'horloge du simulateur
    FD_ZERO(&r); FD_ZERO(&w); FD_ZERO(&e);
  }
  otSysProcessEvents(ot, &r, &w, &e);
  return fd >= 0 && FD_ISSET(fd, &r);
}
