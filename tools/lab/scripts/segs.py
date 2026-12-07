# segs.py: game-range drift segments (retail start, drift, bound bytes, obj, first fn)
import json
B='workspace/build/codex_boundsoutside_1016_02'
d=json.load(open(B+'/bind.json'))
r=[]
for l in open(B+'/gfx.map'):
    p=l.split()
    if len(p)>=4 and p[0].startswith('0001:'):
        v=d.get(p[1])
        if v and v.get('t'):
            t=int(v['t'],16)
            if 0x10001000<=t<0x10062200 and abs(int(p[2],16)-t)<4000: r.append((t,int(p[2],16)-t,v['n'],p[-1],p[1]))
r.sort();prev=None;segs=[]
for t,dr,n,o,nm in r:
    if dr!=prev: segs.append([t,dr,0,o,nm[:45]]); prev=dr
    segs[-1][2]+=n
for s in segs: print(hex(s[0]),s[1],s[2],s[3],s[4])
