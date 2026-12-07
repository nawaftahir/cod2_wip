W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace'
B=W+'/build/codex_boundsoutside_1016_02'
R=open('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll','rb').read()
O=open(B+'/gfx.dll','rb').read()
syms=[]
for l in open(B+'/gfx.map'):
    p=l.split()
    if len(p)>=4 and p[0].startswith('0001:') and len(p[2])==8:
        try: syms.append((int(p[2],16),p[1],p[-1]))
        except: pass
syms=sorted(set(syms))
out=[]
for i,(a,n,ob) in enumerate(syms[:-1]):
    e=syms[i+1][0]; s=a-0x10000000
    if e-a>0x3000 or a>=0x10061000: continue
    seg=range(s,s+e-a)
    bad=sum(1 for k in seg if R[k]!=O[k]); eq=(e-a)-bad
    # in place = mostly equal
    if bad and eq>(e-a)*0.5: out.append((bad,hex(a),e-a,ob,n[:60]))
out.sort(reverse=True)
print(len(out),sum(x[0] for x in out))
for x in out[:30]: print(*x)
