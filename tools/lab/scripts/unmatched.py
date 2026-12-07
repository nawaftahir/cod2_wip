#!/usr/bin/env python3
# unmatched.py [worktree]: unmatched gfx game fns, front to back, paired ours<->retail between matched anchors.
import json, re, sys, os
from pathlib import Path

W = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
B = W / 'workspace/build/codex_boundsoutside_1016_02'
GAME = ((0x10001000, 0x10041db0), (0x10057990, 0x10062200))
game = lambda a: any(lo <= a < hi for lo, hi in GAME)

retail = sorted((int(f['addr'], 16), f['size'], f['name'])
                for f in json.load(open(W / 'workspace/work/proof/retail/functions_gfx10.json'))['functions']
                if not f['thunk'] and game(int(f['addr'], 16)))
bind = json.load(open(B / 'bind.json'))
ok = {int(v['t'], 16) for v in bind.values() if v.get('why') == []}
cmp = {c['name']: c for c in json.load(open(B / 'cmp.json'))}

# our fn addresses from the map
ours = []
for line in open(B / 'gfx.map', errors='replace'):
    m = re.match(r'\s*0001:([0-9a-f]{8})\s+(\S+)\s+([0-9a-f]{8})\s+f\s', line)
    if m and m.group(2) in cmp:
        ours.append((int(m.group(3), 16), m.group(2)))
ours.sort()
ours = [(a, n) for a, n in ours if game(a)]
mine = {n for n, v in bind.items() if v.get('why') == []}

# Mac names by retail address if a table exists

import bisect
oaddr = {n: a for a, n in ours}
anc = sorted((int(v['t'], 16), oaddr[n]) for n, v in bind.items() if v.get('why') == [] and n in oaddr)
ak = [x[0] for x in anc]
free = sorted((a, n) for a, n in ours if n not in mine)
fk = [x[0] for x in free]
draft = {}
od = W / '../../../refrences/opencod2/src/PC/gfx_d3d'
if od.is_dir():
    for f in od.iterdir():
        for m in re.finditer(r'^\w[\w\s\*]*?\b(\w+)\s*\([^;]*?\)\s*\{', f.read_text(errors='replace'), re.M):
            draft.setdefault(m.group(1), f.name)
# Mac names (1.3 MP STABS + Steam MP listing): file per base name
mac = {}
try:
    ms = json.load(open(W / '../../client-1.3/data/mac_stabs.json'))['files']
    for f, fns in ms.items():
        for n, _ in fns:
            b = re.sub(r'^_Z\d+', '', n.lstrip('_'))
            m = re.match(r'(?:Z)?(\d+)(\w+)', n.lstrip('_').lstrip('Z'))
            mac.setdefault(m.group(2)[:int(m.group(1))] if m else n.lstrip('_'), f.rsplit('/', 1)[-1])
    cur = '?'
    for l in open(Path.home() / 'cod2/lab/tn/out/steam_mp.txt', errors='replace'):
        if l.startswith('SO ') and not l.rstrip().endswith('/'): cur = l[3:].strip()
        elif l.startswith('FN '):
            n = l[3:].strip().lstrip('_')
            m = re.match(r'Z(\d+)(\w+)', n)
            mac.setdefault(m.group(2)[:int(m.group(1))] if m else n, 'steam:' + cur)
except OSError:
    pass
rows = []
for r in retail:
    if r[0] in ok: continue
    i = bisect.bisect_right(ak, r[0]) - 1
    want = r[0] + (anc[i][1] - anc[i][0] if i >= 0 else 0)
    j = bisect.bisect_left(fk, want)
    o = min(free[max(j - 1, 0):j + 1], key=lambda x: abs(x[0] - want))
    on = o[1]; osz = cmp[on]['size']
    # masked match at the retail address: size gap is a jump table, not code
    if hex(r[0]) in cmp[on].get('hits', []): osz = r[1]; jt = '*J'
    else: jt = ''
    short = re.sub(r'^[?_]', '', on).split('@')[0]
    rows.append((r[0], r[1], osz, r[1] - osz, short + jt, cmp[on]['obj'], draft.get(short, ''), o[0] - want))
for a, rs, os_, d, n, obj, dr, dist in rows:
    print(f'{a:08x} {rs:5d} {os_:5d} {"" if d is None else d:>5} {obj:22s} {n:40s} {dist:6d} {dr or "-":22s} {mac.get(n, "-")}')
s = sum(r[1] for r in rows); same = sum(r[1] for r in rows if r[3] == 0)
print(f'# {len(rows)} unmatched, {s} B; same-size {sum(1 for r in rows if r[3]==0)} fns {same} B', file=sys.stderr)
