# per function: constant lookups at the constant walk that have no reference and no immediate in the final code
import re,struct,bisect,collections,pefile
B='workspace/build/codex_boundsoutside_1016_13/release/gfx_d3d_mp_x86_s.'
fn=[];rs={}
for l in open(B+'map',errors='ignore'):
    x=re.match(r'\s*000([12]):[0-9a-f]{8}\s+(\S+)\s+([0-9a-f]{8})',l)
    if x:
        a=int(x.group(3),16)
        if x.group(1)=='1': fn.append((a,x.group(2)))
        if x.group(2).startswith('__real@'): rs[x.group(2)]=a
fn=sorted(set(fn)); A=sorted(set(a for a,_ in fn)); at=collections.defaultdict(list)
for a,n in fn: at[n].append(a)
img=pefile.PE(B+'dll',fast_load=True).get_memory_mapped_image()
f=None;L=collections.OrderedDict()
for l in open('workspace/build/ow/rl.txt',errors='ignore'):
    w=l.split()
    if len(w)<2: continue
    if w[0]=='F': f=w[1]
    elif w[0]=='R': L.setdefault(f,[]).append(w[1])
tot=gone=0
for f,c in L.items():
    if f not in at: continue
    for a in at[f][:1]:
        e=A[bisect.bisect_right(A,a)] if bisect.bisect_right(A,a)<len(A) else a+4096
        d=img[a-0x10000000:e-0x10000000]
        for k,n in collections.Counter(c).items():
            h=k[7:]; r=d.count(struct.pack('<I',rs.get(k,1))); im=d.count(struct.pack('<I',int(h[:8],16))) if h[:8]!='00000000' else 0
            tot+=n
            if len(h)==8 and h!='00000000' and r+im<n: gone+=1; print(f[:70],k,'lookups',n,'refs',r,'imm',im)
print(tot,'lookups',gone,'short')
