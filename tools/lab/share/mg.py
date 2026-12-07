#!/usr/bin/env python3
# one shared copy per engine file. mg.py setup|state|dll|exe  (cwd = mp-1.x scratch tree)
import sys,os,re,json,difflib,subprocess,shutil
R=os.getcwd(); V=R[-3:]; S=R+'/src'; B='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/%s/'%V
SD=R+'/build/mg'; os.makedirs(SD,exist_ok=True)
rd=lambda p:open(p,encoding='latin1',newline='').read()
def wr(p,s):
    if os.path.exists(p) and rd(p)==s: return
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='latin1',newline='').write(s)
def norm(L):
    out=[];c=False
    for l in L:
        s=l
        if c:
            if '*/' in s: s=s.split('*/',1)[1]; c=False
            else: out.append(''); continue
        s=re.sub(r'/\*.*?\*/','',s); s=re.sub(r'//.*','',s)
        if '/*' in s: s=s.split('/*')[0]; c=True
        out.append(re.sub(r'\s+','',s))
    return out
def states(L):
    r=[];st=[];c=False;cont=False
    for n,l in enumerate(L):
        r.append((tuple(map(tuple,st)),c,cont)); was=c; k=0; ln=l.rstrip('\r\n')
        while k<len(ln):
            if c:
                e=ln.find('*/',k)
                if e<0: break
                c=False; k=e+2
            elif ln.startswith('//',k): break
            elif ln.startswith('/*',k): c=True; k+=2
            elif ln[k] in '"\'':
                q=ln[k]; e=k+1
                while e<len(ln) and ln[e]!=q: e+=2 if ln[e]=='\\' else 1
                k=e+1 if e<len(ln) else k+1
            else: k+=1
        m=None if was else re.match(r'\s*#\s*(if|endif|else|elif)',ln)
        if m:
            if m.group(1)=='if': st.append([n,0])
            elif m.group(1)=='endif': st.pop()
            else: st[-1][1]+=1
        cont=ln.endswith('\\')
    r.append((tuple(map(tuple,st)),c,cont)); return r
def hunks(c,g):
    nc,ng=norm(c),norm(g); sc,sg=states(c),states(g)
    ops=difflib.SequenceMatcher(None,nc,ng,autojunk=False).get_opcodes()
    H=[[a,b,x,y] for t,a,b,x,y in ops if t!='equal' and (any(nc[a:b]) or any(ng[x:y]))]
    # comment or blank only: the client text stays, so g may drift; map g by anchors instead
    ok=lambda s,a,b: s[a][0]==s[b][0] and not(s[a][1] or s[a][2] or s[b][1] or s[b][2])
    eq={}
    for t,a,b,x,y in ops:
        if t=='equal':
            for k in range(b-a+1): eq.setdefault(a+k,x+k)
    up=[];
    def fit(h):
        a,b,x,y=h
        for t in range(4000):
            for u in range(t+1):
                d=t-u
                if a-u<0 or b+d>len(c): continue
                a2,b2=a-u,b+d
                x2=x-u if u==0 else eq.get(a2); y2=y+d if d==0 else eq.get(b2)
                if x2 is None or y2 is None or x2>x or y2<y: continue
                if ok(sc,a2,b2) and ok(sg,x2,y2): return [a2,b2,x2,y2]
        raise SystemExit('unbalanced %s'%h)
    ch=True
    while ch:
        ch=False; H=[fit(h) for h in H]; H.sort(); o=[]
        for h in H:
            if o and h[0]-o[-1][1]<3: o[-1]=[min(o[-1][0],h[0]),max(o[-1][1],h[1]),min(o[-1][2],h[2]),max(o[-1][3],h[3])]; ch=True
            else: o.append(h)
        H=o
    r=[];p=0
    for a,b,x,y in H: r+=[['=',c[p:a]],['h',c[a:b],g[x:y]]]; p=b
    return [e for e in r+[['=',c[p:]]] if e[0]=='h' or e[1]]
def emit(f,H,st,force=None):
    o=[];k=0
    nl='\r\n' if any(l.endswith('\r\n') for e in H for l in e[1][:3]) else '\n'
    for e in H:
        if e[0]=='=': o+=e[1]; continue
        s=force or st['%s#%d'%(f,k)]; k+=1
        if s=='C': o+=e[1]
        elif s=='G': o+=e[2]
        else:
            fix=lambda L:[l if l.endswith('\n') else l+nl for l in L]
            if not e[1]: o+=['#ifdef GFX_DLL'+nl]+fix(e[2])+['#endif'+nl]
            elif not e[2]: o+=['#ifndef GFX_DLL'+nl]+fix(e[1])+['#endif'+nl]
            else: o+=['#ifdef GFX_DLL'+nl]+fix(e[2])+['#else'+nl]+fix(e[1])+['#endif'+nl]
    return ''.join(o)
def build(t):
    d='/home/nawaf/cod2/test/dev/sdk/sum2004'; x='gfx_d3d_mp_x86_s.dll' if t=='dll' else 'CoD2MP_s.exe'
    out=R+('/build/gfx/release/' if t=='dll' else '/build/release/')+x
    if os.path.exists(out): os.remove(out)
    r=subprocess.run(['make']+(['-f','gfx.mk'] if t=='dll' else [])+['release','DXSDK='+d,'ANCHOR='+B+x],cwd=R,capture_output=True,text=True,errors='replace')
    open(SD+'/last.%s.log'%t,'w').write(r.stdout+r.stderr)
    return os.path.exists(out) and open(out,'rb').read()==open(B+x,'rb').read()
def load(): 
    P=json.load(open(SD+'/pairs.json')); st=json.load(open(SD+'/st.json'))
    return {f:hunks(rd(SD+'/c/'+f).splitlines(1),rd(SD+'/g/'+f).splitlines(1)) for f in P},st
def put(HH,st):
    for f,H in HH.items(): wr(S+'/'+f,emit(f,H,st))
def solve(t,to,only=''):
    HH,st=load(); todo=[k for k,v in st.items() if v=='I' and k.startswith(tuple(only.split(',')))]; n=[0]
    def rec(L):
        if not L: return
        new=dict(st); new.update({k:to for k in L}); put(HH,new); n[0]+=1
        if build(t): st.update(new); json.dump(st,open(SD+'/st.json','w')); print('ok',len(L),L[0],flush=True); return
        if len(L)==1: print('keep',L[0],flush=True); return
        rec(L[:len(L)//2]); rec(L[len(L)//2:])
    # per file first, then halves
    fs=[]
    for k in todo:
        f=k.split('#')[0]
        if not fs or fs[-1][0].split('#')[0]!=f: fs.append([])
        fs[-1].append(k)
    for L in fs: rec(L)
    put(HH,st); print('builds',n[0],'final',build(t),{m:list(st.values()).count(m) for m in 'CGI'})
if __name__=='__main__':
    a=sys.argv[1]
    if a=='state':
        HH,st=load()
        for f in HH: 
            k=[v for q,v in st.items() if q.rsplit('#',1)[0]==f]; print(f,''.join(k)[:150])
    elif a=='put': HH,st=load(); put(HH,st); print([build(t) for t in sys.argv[2:]])
    else: solve(a,sys.argv[2],sys.argv[3] if len(sys.argv)>3 else '')
