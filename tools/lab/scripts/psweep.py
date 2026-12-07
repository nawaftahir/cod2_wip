# psweep.py FUNC FILE...: release-build every param order of FUNC, print the score per order (GFXW = tree)
import itertools,subprocess,sys,re
fn=sys.argv[1];files=sys.argv[2:]
bak={f:open(f).read() for f in files}
def split_args(s,k):
    d=1;args=[];st=k;m=k
    while True:
        c=s[m]
        if c=='(':d+=1
        elif c==')':
            d-=1
            if d==0: args.append(s[st:m]);return args,m
        elif c==',' and d==1: args.append(s[st:m]);st=m+1
        m+=1
def rewrite(s,order):
    out=[];i=0;pat=re.compile(r'\b'+re.escape(fn)+r'\(')
    while True:
        mo=pat.search(s,i)
        if not mo: out.append(s[i:]);break
        k=mo.end();args,m=split_args(s,k)
        out.append(s[i:k]);a=[x.strip() for x in args]
        if len(a)!=len(order): out.append(s[k:m+1]);i=m+1;continue
        out.append(", ".join(a[x] for x in order)+")");i=m+1
    return ''.join(out)
if __name__=='__main__':
    n=None
    for f in files:
        mo=re.search(r'\b'+re.escape(fn)+r'\(',bak[f])
        if mo: n=len(split_args(bak[f],mo.end())[0]);break
    cmd="sh ~/gfx_tools/scripts/release.sh 2>&1 | tail -1; python3 -c \"import pefile;print(hex(pefile.PE('build/codex_boundsoutside_1016_02/release/gfx_d3d_mp_x86_s.dll').sections[0].Misc_VirtualSize))\""
    perms=list(itertools.permutations(range(n)))
    if len(perms)>40:
        import random;random.seed(11);rest=perms[1:];random.shuffle(rest);perms=[perms[0]]+rest[:39]
    try:
        for order in perms[1:]:
            for f in files: open(f,'w').write(rewrite(bak[f],order))
            print(subprocess.run(cmd,shell=True,capture_output=True,text=True).stdout.split(),order,flush=True)
    finally:
        for f in files: open(f,'w').write(bak[f])
