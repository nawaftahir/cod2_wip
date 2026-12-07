import sys,json
bd=sys.argv[1];b=json.load(open(bd+'/bind.json'))
ours={}
for l in open(bd+'/gfx.map'):
    p=l.split()
    if len(p)>=4 and p[1] in b: ours[p[1]]=(int(p[2],16),p[-1])
rows=sorted((ours[s][0],int(v['t'],16),s,v['obj']) for s,v in b.items() if s in ours)
prev=None;ps=None
for o,r,s,obj in rows:
    d=o-r
    if d!=prev: print('%#x r%#x drift %+#x %-22s %s  (prev %s)'%(o,r,d,obj,s[:60],(ps or '')[:40]))
    prev=d;ps=s
