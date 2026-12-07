# rmissing2.py: retail uncalled unnamed bodies absent from ours AND with no our body of similar size at the drift-adjusted address
import pefile,struct,json,re,collections,subprocess
W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/'
B=W+'workspace/build/codex_boundsoutside_1016_02/'
o=pefile.PE(B+'gfx.dll');od=o.sections[0].get_data();base=0x10001000
ost=[i for i in range(0,len(od)-1,16) if od[i]!=0xcc and (i==0 or od[i-1]==0xcc)]
osz={base+s:len(od[s:e].rstrip(b'\xcc')) for s,e in zip(ost,ost[1:])}
bind=json.load(open(B+'bind.json'));om={}
for l in open(B+'gfx.map',errors='replace'):
    m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f',l)
    if m:om[m.group(1)]=int(m.group(2),16)
pairs=sorted((int(v['t'],16),om[n]) for n,v in bind.items() if v.get('why')==[] and n in om and int(v['t'],16)<0x10062200)
def drift(a):
    best=0
    for t,u in pairs:
        if t>a: break
        best=u-t
    return best
for l in open('/tmp/rmiss.txt'):
    a=int(l.split()[0],16);n=int(l.split()[1]);x=a+drift(a)
    near=[(k,v) for k,v in osz.items() if abs(k-x)<=0x40 and abs(v-n)<=0x18]
    if not near: print(l.rstrip(), 'ours@',hex(x))
