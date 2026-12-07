#!/usr/bin/env python3
"""gfx_shift.py <dll>: rdata shift profile (ours->retail delta) where it changes."""
import sys,pefile
A=open(sys.argv[1],'rb').read(); B=open('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll','rb').read()
def sec(d):
    p=pefile.PE(data=d); s=[s for s in p.sections if s.Name.startswith(b'.rdata')][0]
    return s.VirtualAddress,d[s.PointerToRawData:s.PointerToRawData+s.Misc_VirtualSize]
va,a=sec(A); _,b=sec(B)
last=None
for o in range(0,len(a)-32,16):
    k=a[o:o+32]
    if len(set(k))<6: continue
    best=None
    for d in (0,)+tuple(x for r in range(4,0x200,4) for x in (r,-r)):
        if b[o+d:o+d+32]==k: best=d; break
    if best is not None and best!=last:
        print(f'{0x10000000+va+o:#x} shift {best:+#x}'); last=best
