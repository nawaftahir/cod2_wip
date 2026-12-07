#!/usr/bin/env python3
# rawdiff.py <name-substr> <retail-va> [build]: cmp.py-style masked byte diff, prints differing instructions.
import sys, re, json, pefile, capstone
sys.path.insert(0, 'tools')
from renderer_paths import retail_anchor
name, ava = sys.argv[1], int(sys.argv[2], 16)
B = sys.argv[3] if len(sys.argv) > 3 else 'workspace/build/codex_boundsoutside_1016_02'
f = [x for x in json.load(open(B + '/cmp.json')) if name in x['name']][0]
ova = int(next(l.split()[2] for l in open(B + '/gfx.map') if f' {f["name"]} ' in l), 16)
def load(p, va, n):
    pe = pefile.PE(p); base = pe.OPTIONAL_HEADER.ImageBase
    rel = {base + e.rva for b in getattr(pe, 'DIRECTORY_ENTRY_BASERELOC', []) for e in b.entries if e.type == 3}
    return pe.get_data(va - base, n), rel
o, orel = load(B + '/gfx.dll', ova, f['size']); r, rrel = load(str(retail_anchor()), ava, f['size'])
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
ri = {i.address - ava: i for i in md.disasm(r, ava)}
n = 0
for i in md.disasm(o, ova):
    k = i.address - ova; j = ri.get(k)
    mask = {x - ova for p in orel if ova <= p < ova + len(o) for x in range(p, p + 4)}
    if i.size == 5 and i.bytes[0] in (0xe8, 0xe9):
        t = int.from_bytes(i.bytes[1:], 'little', signed=True) + i.address + 5
        if not ova <= t < ova + len(o): mask |= set(range(k + 1, k + 5))
    if not j or any(o[k + m] != r[k + m] for m in range(i.size) if k + m not in mask):
        n += 1
        print(f'+{k:04x} ours {i.mnemonic} {i.op_str:30s} | retail {j.mnemonic + " " + j.op_str if j else "?"}')
print(f['name'], hex(ova), f['size'], 'diff instrs', n)
