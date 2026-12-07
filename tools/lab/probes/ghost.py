# constants whose creating function has no reference to them in the final code
import re,struct,bisect,collections,pefile,sys
B='workspace/build/codex_boundsoutside_1016_13/release/gfx_d3d_mp_x86_s.'
fn=[];rs={}
for l in open(B+'map',errors='ignore'):
    x=re.match(r'\s*000([12]):[0-9a-f]{8}\s+(\S+)\s+([0-9a-f]{8})',l)
    if x:
        a=int(x.group(3),16)
        if x.group(1)=='1': fn.append((a,x.group(2)))
        if x.group(2).startswith('__real@'): rs[a]=x.group(2)
fn.sort(); A=[a for a,_ in fn]
p=pefile.PE(B+'dll',fast_load=True); d=p.sections[0].get_data(); b=0x10000000+p.sections[0].VirtualAddress
use=collections.defaultdict(list)
for i in range(len(d)-3):
    v=struct.unpack_from('<I',d,i)[0]
    if v in rs: use[rs[v]].append(fn[bisect.bisect_right(A,b+i)-1][1])
f=None;n=0
for l in open('/tmp/v/rc.txt',errors='ignore'):
    w=l.split()
    if not w: continue
    if w[0]=='F': f=w[1]
    if w[0]=='R':
        n+=1; c=w[5]
        if f not in use[c]: print(f[:90],c,'users:',len(use[c]),sorted(set(u[:40] for u in use[c]))[:4])
print(n,'constants created')
