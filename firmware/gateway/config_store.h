// Memoire de la configuration : NVS sur la carte, un fichier par cle sur PC.
#pragma once
#include "config.h"
#include "esphome/core/helpers.h"
#ifdef USE_ESP32
#include <bootloader_random.h>
#include <esp_random.h>
#include <nvs.h>
#include "came_tx.h"
#endif

struct ConfigStore {
#ifdef USE_ESP32
  cfg::Read read(const char *key, void *p, size_t n) {
    nvs_handle_t h;
    size_t len = n;
    esp_err_t e = nvs_open("garage", NVS_READONLY, &h);  // espace a part : ESPHome ne l'efface pas avec le sien
    if (e == ESP_OK) {
      e = nvs_get_blob(h, key, p, &len);
      nvs_close(h);
    }
    return e == ESP_OK && len == n ? cfg::Read::OK : e == ESP_ERR_NVS_NOT_FOUND ? cfg::Read::ABSENT : cfg::Read::BAD;
  }
  bool write(const char *key, const void *p, size_t n) {
    nvs_handle_t h;
    if (nvs_open("garage", NVS_READWRITE, &h) != ESP_OK) return false;
    bool ok = nvs_set_blob(h, key, p, n) == ESP_OK && nvs_commit(h) == ESP_OK;
    nvs_close(h);
    return ok;
  }
#else
  static std::string path(const char *key) { return std::string(getenv("GARAGE_MEMOIRE") ?: ".") + "/" + key; }
  cfg::Read read(const char *key, void *p, size_t n) {
    FILE *f = fopen(path(key).c_str(), "rb");
    if (!f) return cfg::Read::ABSENT;
    bool ok = fread(p, 1, n, f) == n;
    fclose(f);
    return ok ? cfg::Read::OK : cfg::Read::BAD;
  }
  bool write(const char *key, const void *p, size_t n) {
    FILE *f = fopen(path(key).c_str(), "wb");
    if (!f) return false;
    bool ok = fwrite(p, 1, n, f) == n;
    return fclose(f) == 0 && ok;
  }
#endif
};
inline ConfigStore config_store;
inline cfg::Settings<ConfigStore> settings(config_store);
inline cfg::Doors<ConfigStore> doors(config_store);

inline cfg::DoorConfig doors_first() {
#ifdef USE_ESP32
  bootloader_random_enable();  // avant la radio : sans elle, esp_random n'est pas un vrai hasard
  auto rnd = esp_random;
#else
  auto rnd = esphome::random_uint32;
#endif
  uint32_t c[2];
  do
    for (uint32_t &x : c) x = came_pack((rnd() & 0xFFFFF0) | 0x4, 24);
  while (c[0] == c[1] || (c[0] & 0xFFFFFF) < 0x100000 || (c[1] & 0xFFFFFF) < 0x100000);
#ifdef USE_ESP32
  bootloader_random_disable();
#endif
  return cfg::doors_default(c[0], c[1]);
}
