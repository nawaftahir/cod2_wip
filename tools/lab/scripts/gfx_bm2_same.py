# unmatched fns in objs lying between two bound fns with equal drift (so slot == retail)
import json,sys,bisect
B=sys.argv[1]+'/workspace/build/codex_boundsoutside_1016_02/'
objs=set(sys.argv[2].split(','))
bind=json.load(open(B+'bind.json')); cmp_=json.load(open(B+'cmp.json'))
m={}
for l in open(B+'gfx.map'):
    p=l.split()
    if len(p)>=5 and p[-2]=='f' and p[0].startswith('0001:'): m[p[1]]=(int(p[-3],16),p[-1])
bd=sorted((m[k][0],int(v['t'],16)-m[k][0]) for k,v in bind.items() if k in m)
ba=[a for a,_ in bd]
for x in cmp_:
    k=x['name']
    if x['hits'] or k not in m or m[k][1] not in objs: continue
    a=m[k][0]; i=bisect.bisect_left(ba,a)
    if i==0 or i>=len(ba): continue
    if bd[i-1][1]==bd[i][1]:
        print(x['size'],k.split('@')[0],m[k][1],hex(a+bd[i][1]))
