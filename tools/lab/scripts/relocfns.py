"""rf.py DLL PAGE: reloc count per 0x10-aligned function start (int3 split) in one page."""
import sys, pefile
p = pefile.PE(sys.argv[1]); pg = int(sys.argv[2], 16)
rel = [e.rva for b in p.DIRECTORY_ENTRY_BASERELOC if b.struct.VirtualAddress == pg for e in b.entries if e.type == 3]
t = p.sections[0]; data = t.get_data(); base = t.VirtualAddress
# function starts: after a run of int3/ret padding, 16-aligned
starts = [pg]
for o in range(pg, pg + 0x1000, 16):
    i = o - base
    if i > 0 and data[i - 1] in (0xcc, 0xc3) and data[i] != 0xcc: starts.append(o)
starts = sorted(set(starts)) + [pg + 0x1000]
for a, b in zip(starts, starts[1:]):
    n = sum(1 for r in rel if a <= r < b)
    if n: print(hex(a + 0x10000000), n)
