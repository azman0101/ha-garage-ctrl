// Trame CAME a code fixe (TOP 12 bits, TAM 24 bits), OOK, te = 320 us. C pur, testable sur PC.
#pragma once
#include <stddef.h>
#include <stdint.h>

#define CAME_TE_US 320
#define CAME_MAX_REPEATS 40  // 1,91 s en 24 bits. Plafond de securite : 2 s par emission
#define CAME_MAX_SEG 50  // 2 (synchro + depart) + 2 * 24 bits

typedef struct { uint8_t level; uint32_t us; } came_seg_t;

// Un code et sa longueur tiennent dans un seul mot : la sauvegarde ne peut pas melanger les deux.
static inline uint32_t came_pack(uint32_t code, int bits) { return ((uint32_t) bits << 24) | code; }

static inline uint32_t came_mask(int bits) { return (1UL << bits) - 1; }

// Ecrit une trame dans out[CAME_MAX_SEG]. Renvoie le nombre de segments, 0 si le format est invalide.
static inline size_t came_encode(uint32_t code, int bits, came_seg_t *out) {
  if ((bits != 12 && bits != 24) || (code & ~came_mask(bits))) return 0;
  size_t n = 0;
  out[n++] = (came_seg_t){0, (uint32_t)(bits == 24 ? 76 : 47) * CAME_TE_US};  // synchronisation
  out[n++] = (came_seg_t){1, CAME_TE_US};                                     // depart
  for (int i = bits - 1; i >= 0; i--) {
    int one = (code >> i) & 1;
    out[n++] = (came_seg_t){0, (uint32_t)(one ? 2 : 1) * CAME_TE_US};
    out[n++] = (came_seg_t){1, (uint32_t)(one ? 1 : 2) * CAME_TE_US};
  }
  return n;
}
