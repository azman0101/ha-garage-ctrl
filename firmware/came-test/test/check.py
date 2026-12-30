#!/usr/bin/env python3
"""Compile came.h sur PC, synthetise le signal radio et le fait decoder par rtl_433 (outil independant)."""
import os, subprocess as sp, tempfile, random, json
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = tempfile.mkdtemp()
open(T + '/m.c', 'w').write('''#include "came.h"
#include <stdio.h>
#include <stdlib.h>
int main(int c,char**v){(void)c;came_seg_t s[CAME_MAX_SEG];size_t n=came_encode(strtoul(v[1],0,16),atoi(v[2]),s);
for(size_t i=0;i<n;i++){printf("%d %u\\n",s[i].level,(unsigned)s[i].us);}
return n==0;}''')
sp.run(['gcc', '-Wall', '-Wextra', '-Werror', '-I', H, T + '/m.c', '-o', T + '/m'], check=True)
FS = 250000
def frame(code, bits):
    return [tuple(map(int, l.split())) for l in sp.run([T + '/m', '%X' % code, str(bits)], capture_output=True, text=True, check=True).stdout.splitlines()]
random.seed(1)
cases = [(0x000004, 24), (0xFFFFFF, 24), (0xA5C3F4, 24), (0x000, 12), (0xFFF, 12), (0xA53, 12)] + [(random.getrandbits(24), 24) for _ in range(4)]
for code, bits in cases:
    f = frame(code, bits); b = bytearray()
    assert len(f) == 2 + 2 * bits
    # Valeurs du contrat CAME, indépendantes des constantes de came.h.
    expected = [(0, 15040 if bits == 12 else 24320), (1, 320)]
    for bit in format(code, '0%db' % bits):
        expected.extend([(0, 320), (1, 640)] if bit == '0' else [(0, 640), (1, 320)])
    assert f == expected, (hex(code), bits, f, expected)
    assert sum(us for _, us in f) == (26880 if bits == 12 else 47680)
    for lvl, us in f * 5 + [(0, 40000)]:
        n = us * FS // 1000000
        b += (bytes([228, 128]) if lvl else bytes([128, 128])) * n
    p = T + '/s_433.92M_250k.cu8'; open(p, 'wb').write(b)
    r = sp.run(['rtl_433', '-r', p, '-R', '0', '-X', 'n=came,m=OOK_PWM,s=320,l=640,r=10000,t=150,bits=%d' % (bits + 1), '-F', 'json'], check=True, capture_output=True, text=True).stdout
    rows = [x for l in r.splitlines() for x in json.loads(l).get('rows', [])]
    v = {int(x['data'], 16) >> (-(bits + 1) % 4) for x in rows}
    assert v == {(1 << bits) | code}, (hex(code), bits, r)
    print('ok %0*X %d bits, trame %.2f ms' % (bits // 4, code, bits, sum(u for _, u in f) / 1000))
for bad in (('1000000', '24'), ('1000', '12'), ('1', '18')):
    assert sp.run([T + '/m', *bad]).returncode == 1
print('tout est bon')
