// Broches. Dans un .h : PlatformIO evalue mal les #if places dans un .ino.
#pragma once
#include <Arduino.h>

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
