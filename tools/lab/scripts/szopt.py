#!/usr/bin/env python3
# szopt.py [allowed VA,...]: best balanced subset of docs/steps.txt fixes (DP over cumulative drift), page-shift model
import re, sys, pickle
tab = pickle.load(open('/tmp/szgain.pkl','rb'))
steps = []
for l in open('/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/docs/steps.txt'):
    m = re.match(r'\s*([+-]\d+)\s+([0-9a-f]+)-([0-9a-f]+)\s+\S+\s*->\s*(\S+)', l)
    if m: steps.append((int(m.group(2),16), int(m.group(1)), m.group(4)[:34]))
allow = set(int(x,16) for x in sys.argv[1].split(',')) if len(sys.argv) > 1 else None
pages = sorted(tab)
def seg(lo, hi, cum): return sum(tab[p].get(-cum, -10**9) - tab[p][0] for p in pages if lo <= p < hi)
bounds = [s[0] for s in steps] + [0x10042000]
best = {0: (seg(0x10001000, bounds[0], 0), [])}
for i, (va, d, n) in enumerate(steps):
    nb = {}
    for cum, (g, ch) in best.items():
        opts = [(cum, ch)]
        if allow is None or va in allow: opts.append((cum + d, ch + [i]))
        for c2, ch2 in opts:
            if abs(c2) > 128: continue
            g2 = g + seg(va, bounds[i+1], c2)
            if c2 not in nb or nb[c2][0] < g2: nb[c2] = (g2, ch2)
    best = nb
g, ch = best.get(0, (None, []))
print('best balanced gain', g)
for i in ch: print('  fix', hex(steps[i][0]), steps[i][1], steps[i][2])
