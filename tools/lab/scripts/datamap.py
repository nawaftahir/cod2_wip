import capstone,re,json
from collections import Counter,defaultdict
R=open('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll','rb').read()
B='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02'
O=open(B+'/gfx.dll','rb').read()
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
b=json.load(open(B+'/bind.json'))
syms={}
for l in open(B+'/gfx.map'):
    p=l.split()
    if len(p)>=4 and p[0].startswith('0001:') and len(p[2])==8: syms[p[1]]=int(p[2],16)
starts=sorted(set(int(v['t'],16) for v in b.values()))
import bisect
pairs=defaultdict(Counter)
for s,v in b.items():
    if s not in syms: continue
    r=int(v['t'],16); o=syms[s]
    i=bisect.bisect_right(starts,r); n=min((starts[i] if i<len(starts) else r+0x200)-r,0x3000)
    ri=list(md.disasm(R[r-0x10000000:r-0x10000000+n],r)); oi=list(md.disasm(O[o-0x10000000:o-0x10000000+n],o))
    for x,y in zip(ri,oi):
        if x.mnemonic!=y.mnemonic: continue
        xs=re.findall(r'0x1[0-9a-f]{7}',x.op_str); ys=re.findall(r'0x1[0-9a-f]{7}',y.op_str)
        if len(xs)!=len(ys): continue
        for p,q in zip(xs,ys):
            if int(p,16)>=0x1018b000: pairs[int(q,16)][int(p,16)]+=1
res={}
for q,c in pairs.items():
    p,n=c.most_common(1)[0]
    if n>=1: res[q]=(p,n,sum(c.values()))
json.dump({hex(k):[hex(v[0]),v[1],v[2]] for k,v in res.items()},open('/home/nawaf/gfx_tools/datamap.json','w'))
print(len(res))
