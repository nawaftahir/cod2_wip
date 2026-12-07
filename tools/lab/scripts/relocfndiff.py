"""relocfndiff.py RETAIL.dll BUILD_DIR: per page where our base-reloc count differs
from retail, list functions whose reloc count differs (ours vs retail).

Retail function extents come from cmp.json hits (matched fns); unmatched fns are
placed by the drift of the nearest preceding matched fn, extent = our size.
"""
import bisect
import json
import sys

import pefile


def relocs(path):
    p = pefile.PE(path)
    return sorted(e.rva + 0x10000000 for b in p.DIRECTORY_ENTRY_BASERELOC
                  for e in b.entries if e.type == 3)


def count(rs, a, b):
    return bisect.bisect_left(rs, b) - bisect.bisect_left(rs, a)


retail, bd = sys.argv[1], sys.argv[2]
rr, orl = relocs(retail), relocs(bd + '/gfx.dll')
fns = []
for line in open(bd + '/gfx.map'):
    f = line.split()
    if len(f) >= 4 and f[0].startswith('0001:') and f[3] == 'f':
        fns.append((int(f[2], 16), f[1]))
fns.sort()
hits = {e['name']: int(e['hits'][0], 16) for e in json.load(open(bd + '/cmp.json')) if e.get('hits')}
pe = pefile.PE(retail); t = pe.sections[0]; data = t.get_data()
rstarts = [0x10001000] + [0x10000000 + t.VirtualAddress + i for i in range(16, len(data), 16)
           if data[i - 1] in (0xcc, 0xc3) and data[i] != 0xcc]
rows, drift = [], 0
for i, (a, n) in enumerate(fns[:-1]):
    size = fns[i + 1][0] - a
    if a >= 0x1010b000:
        break
    if n in hits:
        drift = hits[n] - a
    if n in hits:
        ra = hits[n]
    else:
        # nearest retail start to the drift estimate
        j = bisect.bisect_left(rstarts, a + drift)
        ra = min(rstarts[max(j - 1, 0):j + 1], key=lambda x: abs(x - a - drift))
    k = bisect.bisect_right(rstarts, ra)
    rend = ra + size if n in hits else (rstarts[k] if k < len(rstarts) else ra + size)
    rows.append((a, n, count(orl, a, a + size), count(rr, ra, rend), n in hits, size, rend - ra, ra))
pages = {}
for r in rr:
    pages.setdefault(r & ~0xfff, [0, 0])[1] += 1
for r in orl:
    pages.setdefault(r & ~0xfff, [0, 0])[0] += 1
print('total ours %d retail %d' % (len(orl), len(rr)))
for pg in sorted(pages):
    o, r = pages[pg]
    if o == r or pg >= 0x1010b000:
        continue
    print('page %#x ours %d retail %d (%+d)' % (pg, o, r, o - r))
    for a, n, oc, rc, m, sz, rsz, ra in rows:
        if a & ~0xfff == pg and oc != rc:
            print('   %#x %-56s ours %3d retail %3d  size %d/%d retail@%#x%s' % (a, n[:56], oc, rc, sz, rsz, ra, '' if m else '  unbound'))
