import sys
T='/home/nawaf/gfx_tools/scripts'
R='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll'
M='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02/gfx.map'
rl,rh,ol,oh=[int(x,16) for x in sys.argv[1:5]]
d=open(R,'rb').read()
import json
known=set()
W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace'
for v in json.load(open(W+'/build/codex_boundsoutside_1016_02/bind.json')).values(): known.add(int(v['t'],16))
for l in open(W+'/work/layout/file_layout.tsv'):
    f=l.split('\t')
    if len(f)>2 and f[2]!='-':
        try: known.add(int(f[2],16))
        except: pass
st=sorted(set([va for va in range(rl,rh,16) if va==rl or d[va-0x10000000-1]==0xcc]+[k for k in known if rl<=k<rh]))
rs=[(a,b-a) for a,b in zip(st,st[1:]+[rh])]
syms=set()
for l in open(M):
    p=l.split()
    if len(p)>=4 and p[0].startswith('0001:') and len(p[2])==8:
        v=int(p[2],16)
        if ol<=v<=oh: syms.add((v,p[1]))
syms=sorted(syms)
os_=[(n.split('@@')[0],b[0]-a[0]) for a,b,n in [(syms[i],syms[i+1],syms[i][1]) for i in range(len(syms)-1)]]
for i in range(max(len(rs),len(os_))):
    r=rs[i] if i<len(rs) else (0,0); o=os_[i] if i<len(os_) else ('',0)
    print('**' if r[1]!=o[1] else '  ', '%#x %5x   %5x %s'%(r[0],r[1],o[1],o[0]))
