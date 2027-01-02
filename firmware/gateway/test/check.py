#!/usr/bin/env python3
"""Compile came_tx.h sur PC avec un faux ESP-IDF : ordre alimentation/signal, durees emises, pannes du pilote."""
import os, subprocess as sp, tempfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = tempfile.mkdtemp()
for d in ('driver',): os.mkdir(f'{T}/{d}')
for h in ('driver/gpio.h', 'driver/rmt_encoder.h', 'driver/rmt_tx.h', 'esp_rom_sys.h'):
    open(f'{T}/{h}', 'w').write('#pragma once\n#include "fake.h"\n')
open(T + '/fake.h', 'w').write('''#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
typedef int gpio_num_t; typedef int esp_err_t;
#define ESP_OK 0
#define GPIO_MODE_OUTPUT 1
#define RMT_CLK_SRC_DEFAULT 0
struct rmt_symbol_word_t { uint32_t duration0:15, level0:1, duration1:15, level1:1; };
typedef int *rmt_channel_handle_t; typedef int *rmt_encoder_handle_t;
struct rmt_tx_channel_config_t { int gpio_num, clk_src; uint32_t resolution_hz; size_t mem_block_symbols, trans_queue_depth; };
struct rmt_copy_encoder_config_t {}; struct rmt_transmit_config_t { int loop_count; struct { int eot_level; } flags; };
inline int h; inline bool fail(const char *n) { const char *f = getenv("FAIL"); return f && !strcmp(f, n); }
#define F(n) printf("%s\\n", n); return fail(n)
inline void gpio_reset_pin(int) {}
inline void gpio_set_level(int p, int v) { printf("gpio %d %d\\n", p, v); }
inline void gpio_set_direction(int, int) {}
inline void esp_rom_delay_us(int u) { printf("wait %d\\n", u); }
inline int rmt_new_tx_channel(const rmt_tx_channel_config_t *c, int **o) { if (c->resolution_hz != 1000000) abort(); if (!fail("new")) *o = &h; F("new"); }
inline int rmt_new_copy_encoder(const rmt_copy_encoder_config_t *, int **o) { if (!fail("enc")) *o = &h; F("enc"); }
inline int rmt_enable(int *) { F("enable"); }
inline int rmt_transmit(int *, int *, const void *d, size_t n, const rmt_transmit_config_t *) {
  auto *s = (const rmt_symbol_word_t *) d;
  for (size_t i = 0; i < n / sizeof(*s); i++) printf("seg %d %d\\nseg %d %d\\n", s[i].level0, s[i].duration0, s[i].level1, s[i].duration1);
  F("tx"); }
inline int rmt_tx_wait_all_done(int *, int) { F("done"); }
inline int rmt_disable(int *) { F("disable"); }
inline int rmt_del_channel(int *) { F("delch"); }
inline int rmt_del_encoder(int *) { F("delenc"); }
''')
open(T + '/m.cpp', 'w').write('#include "came_tx.h"\nint main(int c,char**v){return came_transmit(came_pack(strtoul(v[1],0,16),atoi(v[2])),atoi(v[3]),10,11)?0:1;}')
sp.run(['g++', '-std=c++20', '-Wall', '-Werror', '-I', T, '-I', H, T + '/m.cpp', '-o', T + '/m'], check=True)

def run(code, bits, fail='', fois=20):
    r = sp.run([T + '/m', code, str(bits), str(fois)], capture_output=True, text=True, env={'FAIL': fail})
    return r.returncode, r.stdout.splitlines()

OFF = ['gpio 10 0', 'gpio 11 1']
for code, bits in (('A5C3F4', 24), ('000004', 24), ('FFFFFF', 24), ('A53', 12)):
    want = [(0, 24320 if bits == 24 else 15040), (1, 320)]
    for b in format(int(code, 16), f'0{bits}b'):
        want += [(0, 320), (1, 640)] if b == '0' else [(0, 640), (1, 320)]
    rc, out = run(code, bits)
    seg = [tuple(map(int, l.split()[1:])) for l in out if l.startswith('seg')]
    order = [l for l in out if not l.startswith('seg')]
    assert rc == 0 and seg == want * 20, code
    assert order == OFF + ['new', 'enc', 'enable', 'gpio 11 0', 'wait 5000', 'tx', 'done', 'disable', 'delch', 'delenc'] + OFF, order
    print('ok', code, bits, 'bits,', sum(u for _, u in seg) / 1000, 'ms')
for fois in (5, 40):
    rc, out = run('FFFFFF', 24, fois=fois)
    duree = sum(int(l.split()[2]) for l in out if l.startswith('seg'))
    assert rc == 0 and duree == fois * 47680 <= 2e6, (fois, duree)
for fois in (0, -1, 41, 1000):
    assert run('FFFFFF', 24, fois=fois) == (1, []), fois
for f in ('new', 'enc', 'enable', 'tx', 'done'):
    rc, out = run('A5C3F4', 24, f)
    assert rc == 1 and out[-2:] == OFF, f
    assert ('gpio 11 0' in out) == (f in ('tx', 'done')), f
for code, bits in (('0', 0), ('A53', 13), ('1000', 12)):
    assert run(code, bits) == (1, []), (code, bits)
print('tout est bon')
