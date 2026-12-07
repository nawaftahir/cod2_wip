# convdiff.py: per callee, compare how retail vs ours set up calls (stack pushes + ret imm) to find LTCG convention mismatches
import json,re,capstone,collections
R=open('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll','rb').read()
Bd='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02'
O=open(Bd+'/gfx.dll','rb').read(); B=0x10000000
b=json.load(open(Bd+'/bind.json'))
ours={}
for l in open('/tmp/rbo/map_cur'):
  p=l.split()
  if len(p)>=4 and p[0].startswith('0001:') and re.fullmatch('[0-9a-f]{8}',p[2]): ours[p[1]]=int(p[2],16)
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def retimm(buf,a):
  for x in md.disasm(buf[a-B:a-B+0x1000],a):
    if x.mnemonic=='ret': return x.op_str or '0'
  return '?'
rows=[]
for k,v in b.items():
  if k not in ours or k.startswith('_'): continue
  r=int(v['t'],16); o=ours[k]
  rr,oo=retimm(R,r),retimm(O,o)
  if rr!=oo: rows.append((k,hex(r),rr,oo,v['n']))
for x in sorted(rows,key=lambda x:x[1]): print(*x)
print(len(rows),'functions with different ret imm (stack arg count)')
