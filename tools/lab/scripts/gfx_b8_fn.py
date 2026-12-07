import json,sys
b=sys.argv[1]; obj=sys.argv[2]
bind=json.load(open(b+'/bind.json'))
rows=[]
for l in open(b+'/gfx.map',errors='ignore'):
    p=l.split()
    if len(p)>=5 and p[-2]=='f' and p[-1].startswith(obj): rows.append((int(p[-3],16),p[1]))
rows.sort()
for i,(a,n) in enumerate(rows):
    sz=rows[i+1][0]-a if i+1<len(rows) else 0
    v=bind.get(n); t=int(v['t'],16) if v and not v['why'] else None
    print(hex(a),sz,hex(t) if t else '-',(a-t) if t else '',n[:60])
