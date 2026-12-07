# callcount.py: bound fns whose direct-call count differs (retail vs ours); ours<retail = we inline a site retail calls
import json,re,struct,pefile,collections
W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/'
B=W+'workspace/build/codex_boundsoutside_1016_02/'
def cnt(p):
    pe=pefile.PE(p);d=pe.sections[0].get_data();b=0x10001000
    c=collections.Counter()
    for i in range(len(d)-5):
        if d[i]==0xe8: c[b+i+5+struct.unpack('<i',d[i+1:i+5])[0]]+=1
    return c
rc=cnt(W+'../../binaries/windows/1.0/gfx_d3d_mp_x86_s.dll');oc=cnt(B+'gfx.dll')
bind=json.load(open(B+'bind.json'))
o={}
for l in open(B+'gfx.map',errors='replace'):
    m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f',l)
    if m:o[m.group(1)]=int(m.group(2),16)
for n,v in sorted(bind.items(),key=lambda x:x[1]['t']):
    t=int(v['t'],16)
    if n in o and t<0x10062200 and rc[t]!=oc[o[n]]: print(f'{rc[t]:3d} {oc[o[n]]:3d} {v["t"]} {n[:70]}')
