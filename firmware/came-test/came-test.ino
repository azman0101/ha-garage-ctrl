// Test radio CAME 433,92 MHz : ESP32 + emetteur OOK (FS1000A ou equivalent).
// Deux portes, deux codes 24 bits aleatoires gardes en memoire. Voir README.md.
#include <Arduino.h>
#include <Preferences.h>
#include <bootloader_random.h>
#include "came.h"

#ifndef TX_PIN
#define TX_PIN 4
#endif
#ifndef BTN_PIN
#if CONFIG_IDF_TARGET_ESP32 || CONFIG_IDF_TARGET_ESP32S2 || CONFIG_IDF_TARGET_ESP32S3
#define BTN_PIN 0
#else
#define BTN_PIN 9
#endif
#endif
#define REPEATS 20  // ~1 s en 24 bits

struct Door { uint32_t code; uint8_t bits; };
static Door door[2];
static Preferences prefs;

static void save(int d) {
  char k[4] = {'c', char('1' + d), 0};
  prefs.putUInt(k, door[d].code);
  k[0] = 'b';
  prefs.putUChar(k, door[d].bits);
}

static void randomCode(int d) {
  bootloader_random_enable();  // vrai alea sans Wi-Fi ni Bluetooth
  do {
    // Quartet de poids faible fixe, comme un numero de bouton ; le reste est aleatoire.
    door[d] = {(esp_random() & 0xFFFFF0UL) | 0x4, 24};
  } while (door[d].code < 0x100000 || door[d].code == door[1 - d].code);
  bootloader_random_disable();
  save(d);
}

static void show() {
  for (int d = 0; d < 2; d++)
    Serial.printf("Porte %d : %0*lX (%u bits)\n", d + 1, door[d].bits / 4, (unsigned long)door[d].code, door[d].bits);
}

static void send(int d) {
  came_seg_t s[CAME_MAX_SEG];
  size_t n = came_encode(door[d].code, door[d].bits, s);
  if (!n) { Serial.println("Code invalide"); return; }
  Serial.printf("Emission porte %d...", d + 1);
  Serial.flush();
  // Echeances absolues : les retards d'interruption ne s'accumulent pas.
  int64_t t = esp_timer_get_time();
  for (int r = 0; r < REPEATS; r++)
    for (size_t i = 0; i < n; i++) {
      digitalWrite(TX_PIN, s[i].level);
      t += s[i].us;
      while (esp_timer_get_time() < t) {}
    }
  digitalWrite(TX_PIN, LOW);
  Serial.println(" ok");
}

static void help() {
  Serial.println("\n1 / 2       emettre porte 1 / 2 (ou bouton BOOT : 1 ou 2 appuis)\n"
                 "v           voir les codes\n"
                 "c1 A1B2C4   imposer un code a la porte 1 : 6 chiffres hexa = 24 bits, 3 = 12 bits\n"
                 "n1          nouveau code aleatoire pour la porte 1 (a reapprendre au moteur)");
}

static void command(String l) {
  l.trim();
  if (l == "1" || l == "2") { send(l[0] - '1'); return; }
  if (l == "v") { show(); return; }
  if (l.length() >= 2 && (l[1] == '1' || l[1] == '2')) {
    int d = l[1] - '1';
    if (l[0] == 'n' && l.length() == 2) { randomCode(d); show(); return; }
    if (l[0] == 'c') {
      String h = l.substring(2);
      h.trim();
      bool ok = h.length() == 3 || h.length() == 6;
      for (size_t i = 0; i < h.length(); i++) ok = ok && isxdigit((unsigned char)h[i]);
      if (ok) {
        door[d] = {(uint32_t)strtoul(h.c_str(), nullptr, 16), (uint8_t)(h.length() * 4)};
        save(d);
        show();
        return;
      }
    }
  }
  help();
}

void setup() {
  digitalWrite(TX_PIN, LOW);
  pinMode(TX_PIN, OUTPUT);
  pinMode(BTN_PIN, INPUT_PULLUP);
  Serial.begin(115200);
  delay(1500);
  prefs.begin("came", false);
  for (int d = 0; d < 2; d++) {
    char k[4] = {'c', char('1' + d), 0};
    door[d].code = prefs.getUInt(k, 0);
    k[0] = 'b';
    door[d].bits = prefs.getUChar(k, 0);
  }
  for (int d = 0; d < 2; d++)
    if (!door[d].bits) randomCode(d);
  help();
  show();
}

void loop() {
  static String line;
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (line.length()) command(line);
      line = "";
    } else if (line.length() < 32) line += c;
  }

  // Bouton : compte les appuis, puis emet 500 ms apres le dernier relachement.
  static bool last = true;
  static int presses = 0;
  static uint32_t edge = 0;
  bool up = digitalRead(BTN_PIN);
  if (up != last && millis() - edge > 30) {
    last = up;
    edge = millis();
    if (!up) presses++;
  }
  if (presses && up && last && millis() - edge > 500) {
    if (presses <= 2) send(presses - 1);
    presses = 0;
  }
  delay(2);
}
