#!/usr/bin/env python3
# slots.py LO HI: per-function slot (spacing to next fn) ours vs retail inside a retail range, with running drift.
import json,re,sys,bisect
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
B='workspace/build/codex_boundsoutside_1016_02'
ret=sorted(int(f['addr'],16) for f in json.load(open('workspace/work/proof/retail/functions_gfx10.json'))['functions'])
ours=[]
for l in open(B+'/gfx.map'):
    m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f',l)
    if m: ours.append((int(m.group(2),16),m.group(1)))
ours.sort(); oa=[a for a,_ in ours]
b=json.load(open(B+'/bind.json')); ok={int(v['t'],16):n for n,v in b.items() if not v['why']}
unm={int(l.split()[0],16):l.split() for l in open('/tmp/unm.txt')}
i=bisect.bisect_left(ret,lo); 
# anchor: ours addr of first matched fn at/after lo
while ret[i] not in ok: i+=1
o=dict((n,a) for a,n in ours)[ok[ret[i]]]; j=oa.index(o)
while ret[i]<hi:
    rs=ret[i+1]-ret[i]; os_=oa[j+1]-oa[j]; d=oa[j]-ret[i]
    tag='M' if ret[i] in ok else ' '
    print(f'{ret[i]:08x} drift {d:5d} retail {rs:5d} ours {os_:5d} {"" if rs==os_ else "<<"+str(os_-rs)} {tag} {ours[j][1][:45]}')
    i+=1; j+=1
