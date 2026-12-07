# stepfns.py <retail_lo> <retail_hi>: ours vs retail function slots between bound anchors in a retail range
import json,sys
B='workspace/build/codex_boundsoutside_1016_02'
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
d=json.load(open(B+'/bind.json'))
ours=[]
for l in open(B+'/gfx.map'):
    p=l.split()
    if len(p)>=4 and p[0].startswith('0001:'):
        try:ours.append((int(p[2],16),p[1],p[-1]))
        except:pass
ours.sort()
f=json.load(open('workspace/work/proof/retail/functions_gfx10.json'))
fl=sorted(int(x['addr'],16) for v in f.values() if isinstance(v,list) for x in v)
bound={int(v['t'],16):n for n,v in d.items() if v.get('t')}
starts=sorted(set(fl)|set(bound))
oa={n:a for a,n,o in ours}
for i,a in enumerate(starts):
    if not lo<=a<hi: continue
    nxt=starts[i+1]
    print('R',hex(a),nxt-a,bound.get(a,'')[:50])
print('--- ours')
olo=oa.get(bound.get(lo,''),None)
for i,(a,n,o) in enumerate(ours):
    if olo and olo-0x400<=a<olo+(hi-lo)+0x400 and a>=olo:
        if a> olo+(hi-lo)+0x100: break
        v=d.get(n,{});print('O',hex(a),ours[i+1][0]-a,v.get('t',''),n[:50])
