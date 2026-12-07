import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from mg import *
pairs=json.load(open(SD+'/pairs.json'))
HH={f:hunks(rd(SD+'/c/'+f).splitlines(1),rd(SD+'/g/'+f).splitlines(1)) for f in sorted(pairs)}
st={'%s#%d'%(f,k):'I' for f,H in HH.items() for k in range(sum(e[0]=='h' for e in H))}
json.dump(st,open(SD+'/st.json','w')); put(HH,st)
for f,H in HH.items(): print(f,sum(e[0]=='h' for e in H))

def pp(s,d):
    o=[];k=[]
    for l in s.splitlines(1):
        t=l.strip()
        if t in('#ifdef GFX_DLL','#ifndef GFX_DLL'): k.append([1,(t[3]=='d')==d]); continue
        if re.match(r'#\s*if',t): k.append([0,True])
        elif t.startswith('#else') and k and k[-1][0]: k[-1][1]^=True; continue
        elif re.match(r'#\s*endif',t) and k:
            if k.pop()[0]: continue
        if all(x[1] for x in k): o.append(l)
    return o
z=lambda L:[x for x in norm(L) if x]
for f,H in HH.items():
    s=emit(f,H,{},'I')
    for d,n in((False,'c'),(True,'g')):
        a=z(pp(s,d)); b=z(rd(SD+'/%s/'%n+f).splitlines(1))
        if a!=b: i=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),-1); print('MISMATCH',f,n,len(a),len(b),a[i:i+2],b[i:i+2])
