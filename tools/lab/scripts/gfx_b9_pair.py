import pefile,difflib
from capstone import *
md=Cs(CS_ARCH_X86,CS_MODE_32)
def load(p):
    pe=pefile.PE(p);return pe.get_memory_mapped_image(),pe.OPTIONAL_HEADER.ImageBase
def mn(img,base,a,n):
    return [i.mnemonic for i in md.disasm(bytes(img[a-base:a-base+n]),a) if i.mnemonic!='int3']
R=load('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll')
O=load('build/codex_boundsoutside_1016_02/gfx.dll')
rs=[(int(l.split()[0],16),int(l.split()[1])) for l in open('/tmp/gfx_b9_rf.txt')]
os_=[(int(l.split()[0],16),int(l.split()[1]),l.split()[-1]) for l in open('/tmp/gfx_b9_fn.txt') if int(l.split()[1])]
om=[(a,n,nm,mn(*O,a,n)) for a,n,nm in os_]
used=set()
for a,n in rs:
    m=mn(*R,a,n); best=(0,None)
    for oa,on,nm,omn in om:
        s=difflib.SequenceMatcher(None,m,omn,autojunk=False).ratio()
        if s>best[0]: best=(s,(on,nm))
    print(hex(a),n,best[1][0],n-best[1][0],round(best[0],2),best[1][1][:50])
