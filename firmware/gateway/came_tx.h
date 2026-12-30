// Emission CAME par le peripherique RMT. Le canal n'existe que pendant l'emission :
// un canal RMT actif en permanence interdirait la veille legere.
#pragma once
#include <driver/gpio.h>
#include <driver/rmt_encoder.h>
#include <driver/rmt_tx.h>
#include <esp_rom_sys.h>
#include "came.h"
#include <bootloader_random.h>

#define CAME_REPEATS 20  // ~1 s en 24 bits

// Un code et sa longueur tiennent dans un seul mot : la sauvegarde ne peut pas melanger les deux.
static inline uint32_t came_pack(uint32_t code, int bits) { return ((uint32_t)bits << 24) | code; }

static inline void came_radio_off(gpio_num_t ask, gpio_num_t pwr_n) {
  gpio_reset_pin(ask);
  gpio_set_level(ask, 0);
  gpio_set_direction(ask, GPIO_MODE_OUTPUT);
  gpio_set_level(pwr_n, 1);
  gpio_set_direction(pwr_n, GPIO_MODE_OUTPUT);
}

// Bloque ~1 s. Renvoie false si rien, ou pas tout, n'a ete emis.
static inline bool came_transmit(uint32_t packed, gpio_num_t ask, gpio_num_t pwr_n) {
  came_seg_t s[CAME_MAX_SEG];
  size_t n = came_encode(packed & 0xFFFFFF, packed >> 24, s);
  if (!n) return false;
  static rmt_symbol_word_t sym[CAME_REPEATS * CAME_MAX_SEG / 2];
  size_t w = 0;
  for (int r = 0; r < CAME_REPEATS; r++)
    for (size_t i = 0; i < n; i += 2, w++) {
      sym[w].level0 = s[i].level;
      sym[w].duration0 = s[i].us;
      sym[w].level1 = s[i + 1].level;
      sym[w].duration1 = s[i + 1].us;
    }

  rmt_channel_handle_t ch = nullptr;
  rmt_encoder_handle_t enc = nullptr;
  rmt_tx_channel_config_t cc = {};
  cc.gpio_num = ask;
  cc.clk_src = RMT_CLK_SRC_DEFAULT;
  cc.resolution_hz = 1000000;  // 1 us
  cc.mem_block_symbols = 48;
  cc.trans_queue_depth = 1;
  rmt_copy_encoder_config_t ec = {};
  rmt_transmit_config_t tc = {};  // sortie basse a la fin

  came_radio_off(ask, pwr_n);
  bool ok = rmt_new_tx_channel(&cc, &ch) == ESP_OK && rmt_new_copy_encoder(&ec, &enc) == ESP_OK;
  bool enabled = ok && rmt_enable(ch) == ESP_OK;
  if (enabled) {
    gpio_set_level(pwr_n, 0);
    esp_rom_delay_us(5000);  // demarrage du MICRF113 et du quartz, ASK a 0
    ok = rmt_transmit(ch, enc, sym, w * sizeof(sym[0]), &tc) == ESP_OK && rmt_tx_wait_all_done(ch, 2000) == ESP_OK;
    rmt_disable(ch);
  }
  if (ch) rmt_del_channel(ch);
  if (enc) rmt_del_encoder(enc);
  came_radio_off(ask, pwr_n);
  return ok && enabled;
}
