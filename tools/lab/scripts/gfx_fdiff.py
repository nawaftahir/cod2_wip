#!/usr/bin/env python3
"""gfx_fdiff.py <dll> <retail_va> <ours_va>: normalized instruction diff of one function (int3-pad end)."""
import sys,capstone,difflib,re
R='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll'
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def body(f,va):
    d=open(f,'rb').read(); o=va-0x10000000; n=0
    # walk real instructions; stop at an int3 run that reaches a 16-byte boundary
    for ins in md.disasm(d[o:o+0x20000],va):
        if ins.mnemonic=='int3':
            k=o+n
            while d[k]==0xcc: k+=1
            if k%16==0: return d[o:o+n]
        n+=ins.size
    return d[o:o+n]
def dis(f,va):
    b=body(f,va); return [re.sub(r'0x[0-9a-f]{5,}','X',f'{i.mnemonic} {i.op_str}') for i in md.disasm(b,va)],len(b)
a,la=dis(R,int(sys.argv[2],16)); b,lb=dis(sys.argv[1],int(sys.argv[3],16))
print(f'retail {la:#x} ours {lb:#x}')
for l in difflib.unified_diff(a,b,lineterm='',n=1): print(l)
