import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from mg import *
for f in json.load(open(SD+'/pairs.json')):
    c=rd(SD+'/c/'+f).splitlines(1); g=rd(SD+'/g/'+f).splitlines(1)
    if not any('COD2_SDK_TYPES' in l for l in g) or any('COD2_SDK_TYPES' in l for l in c): continue
    st=[];B=[]
    for n,l in enumerate(g):
        m=re.match(r'\s*#\s*(if|endif|else)',l)
        if not m: continue
        if m.group(1)=='if': st.append((n,'#ifndef COD2_SDK_TYPES' in l))
        elif m.group(1)=='endif':
            p,k=st.pop()
            if k: B.append((p,n))
        elif st[-1][1]: print('else in guard',f,n)
    skip={x for b in B for x in b}; keep=[i for i in range(len(g)) if i not in skip]
    ops=difflib.SequenceMatcher(None,norm(c),norm([g[i] for i in keep]),autojunk=False).get_opcodes()
    inv={}
    for t,a,b,x,y in ops:
        if t=='equal' or b-a==y-x:
            for k in range(b-a): inv[keep[x+k]]=a+k
    pre={};post={};miss=0
    for p,q in B:
        ins=[i for i in range(p+1,q) if i in inv]
        if not ins: miss+=1; continue
        pre.setdefault(inv[ins[0]],[]).append(g[p]); post.setdefault(inv[ins[-1]],[]).append(g[q])
    o=[]
    for i,l in enumerate(c): o+=pre.get(i,[])+[l]+post.get(i,[])
    wr(SD+'/c/'+f,''.join(o)); print(f,len(B),'gfx-only blocks',miss)
