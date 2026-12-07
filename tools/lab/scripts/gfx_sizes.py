#!/usr/bin/env python3
"""gfx_sizes.py <build dir> [tu substring]: per-function body size retail vs ours (int3-pad end), mismatches only."""
import sys,re
R='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll'
rd=open(R,'rb').read(); b=sys.argv[1]; od=open(b+'/gfx.dll','rb').read()
def size(d,va):
    o=va-0x10000000; i=o
    while True:
        j=d.find(b'\xcc',i,o+0x8000)
        if j<0: raise ValueError
        k=j
        while d[k]==0xcc: k+=1
        if k%16==0: return j-o,k-o
        i=k
ours={}
for l in open(b+'/gfx.map',errors='ignore'):
    m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f\s+(\S+)',l)
    if m: ours[m.group(1)]=(int(m.group(2),16),m.group(3))
tot=0
lay='/'.join(b.split('/')[:-2])+'/work/layout/file_layout.tsv'
for l in open(lay):
    f=l.rstrip('\n').split('\t')
    if len(f)<4 or f[2]=='-' or f[1] not in ours: continue
    if len(sys.argv)>2 and sys.argv[2] not in f[0]: continue
    ra=int(f[2],16); oa,obj=ours[f[1]]
    try: rs,rslot=size(rd,ra); os_,oslot=size(od,oa)
    except Exception: continue
    if rslot!=oslot:
        tot+=oslot-rslot
        print(f'{oslot-rslot:+5d} slot r{rslot:#x} o{oslot:#x} body r{rs:#x} o{os_:#x} {ra:#x} {f[0].split("/")[-1]} {f[1][:60]}')
print('net',tot)
