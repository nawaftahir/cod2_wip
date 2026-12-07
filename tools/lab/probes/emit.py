# groups of constants by first function (compile order) that references them in the final code
import re,struct,bisect,collections,pefile,capstone
B='workspace/build/codex_boundsoutside_1016_13/release/gfx_d3d_mp_x86_s.'
fn=set();rs={}
for l in open(B+'map',errors='ignore'):
    x=re.match(r'\s*000([12]):[0-9a-f]{8}\s+(\S+)\s+([0-9a-f]{8})',l)
    if x:
        a=int(x.group(3),16)
        if x.group(1)=='1': fn.add((a,x.group(2)))
        if x.group(2).startswith('__real@'): rs[a]=x.group(2)[7:]
fn=sorted(fn); A=[a for a,_ in fn]
p=pefile.PE(B+'dll',fast_load=True); d=p.sections[0].get_data(); b=0x10000000+p.sections[0].VirtualAddress
cre={};idx={};f=None;k=0;n=0
for l in open('/tmp/v/rc.txt',errors='ignore'):
    w=l.split()
    if not w: continue
    if w[0]=='F': n+=1; f=w[1]; idx.setdefault(f,n)
    if w[0]=='R': k+=1; cre[w[5][7:]]=(k,f,int(w[1],16))
refs=collections.defaultdict(list)
for i in range(len(d)-3):
    v=struct.unpack_from('<I',d,i)[0]
    if v in rs: refs[rs[v]].append((b+i,fn[bisect.bisect_right(A,b+i)-1][1]))
grp=collections.defaultdict(list); adr={v:a for a,v in rs.items()}
for c,u in refs.items():
    u=[(idx[g],g,a) for a,g in u if g in idx]
    if u and c in cre: m=min(u); grp[m[0],m[1]].append((adr[c],c,m[2],cre[c]))
for (i,f),l in sorted(grp.items()):
    if len(l)<2: continue
    l.sort(); ro=sorted(x[2] for x in l); co=sorted(x[3][0] for x in l)
    print(i,f[:44],' '.join(f"{x[1]}@{x[0]&0xfff:x}(ref{ro.index(x[2])+1},cre{co.index(x[3][0])+1}{'' if x[3][1]==f else ',OLD'})" for x in l))
