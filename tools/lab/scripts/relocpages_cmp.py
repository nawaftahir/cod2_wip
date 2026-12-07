"""rp.py A.dll B.dll: per-4KB-page base-reloc counts that differ."""
import sys, pefile
def pages(f):
    p = pefile.PE(f); r = {}
    for b in p.DIRECTORY_ENTRY_BASERELOC:
        r[b.struct.VirtualAddress] = sum(1 for e in b.entries if e.type == 3)
    return r
a, b = pages(sys.argv[1]), pages(sys.argv[2])
print('totals', sum(a.values()), sum(b.values()))
for k in sorted(set(a) | set(b)):
    if a.get(k) != b.get(k): print(hex(k), a.get(k), b.get(k))
