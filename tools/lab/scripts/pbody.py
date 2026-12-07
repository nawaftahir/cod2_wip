#!/usr/bin/env python3
# pbody.py <sym-substring>: body size (to last non-int3 byte) of a fn in gfx-sz's last tuprobe dll
import sys, glob, os, re, pefile
d = '/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-sz/workspace/build/tuprobe/'
m = max(glob.glob(d + '*.map'), key=os.path.getmtime)
syms = sorted((int(l.split()[2], 16), l.split()[1]) for l in open(m, errors='replace') if re.match(r'\s*0001:[0-9a-f]{8}\s+\S+\s+[0-9a-f]{8}', l))
pe = pefile.PE(m[:-4] + '.dll'); base = pe.OPTIONAL_HEADER.ImageBase
for i, (a, n) in enumerate(syms[:-1]):
    if sys.argv[1] in n:
        b = pe.get_data(a - base, syms[i + 1][0] - a)
        e = len(b)
        while e and b[e - 1] == 0xcc: e -= 1
        print(hex(a), n, 'body', hex(e), 'slot', hex(len(b)))
