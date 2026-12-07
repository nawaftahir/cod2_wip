import json,re
B='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02'
R='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll'
d=open(R,'rb').read();o=open(B+'/gfx.dll','rb').read()
b=json.load(open(B+'/bind.json'))
ours={}
for l in open(B+'/gfx.map'):
    p=l.split()
    if len(p)>=4 and p[1] in b and p[0].startswith('0001:'): ours[p[1]]=(int(p[2],16),p[-1])
import capstone
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def fnlen(buf,va):
    o=va-0x10000000;n=0
    for ins in md.disasm(buf[o:o+0x20000],va):
        if ins.mnemonic=='int3':
            k=o+n
            while buf[k]==0xcc: k+=1
            if k%16==0: return n
        n+=ins.size
    return n
lay={}
for l in open('/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/work/layout/file_layout.tsv'):
    f=l.rstrip('\n').split('\t')
    if len(f)>2 and f[2]!='-' and f[1] not in b:
        try: lay[f[1]]={'t':'0x'+f[2],'obj':f[0].split('/')[-1].replace('.cpp','.obj')}
        except: pass
for l in open(B+'/gfx.map'):
    p=l.split()
    if len(p)>=4 and p[1] in lay and p[0].startswith('0001:'): ours[p[1]]=(int(p[2],16),p[-1])
b.update(lay)
rows=[]
for s,v in b.items():
    if s not in ours or ':' in v['obj']: continue
    r=int(v['t'],16);ov,obj=ours[s]
    a=fnlen(d,r);c=fnlen(o,ov)
    if a!=c: rows.append((abs(a-c),a-c,hex(r),hex(a),hex(c),obj,s[:60]))
rows.sort()
print(len(rows))
for x in rows: print(*x)
