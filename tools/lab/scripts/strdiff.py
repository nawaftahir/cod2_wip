# strdiff.py: printable strings in .rdata present only in retail / only in ours
import re
R=open('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll','rb').read()
O=open('/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02/gfx.dll','rb').read()
def S(b): 
  seg=b[0x10c000:0x19e000]; out={}
  for m in re.finditer(rb'[\x09\x0a\x20-\x7e]{5,}\x00',seg): out.setdefault(m.group()[:-1],0x1010c000+m.start())
  return out
r,o=S(R),S(O)
print('== retail only'); [print(hex(a),repr(s)[:150]) for s,a in sorted(r.items(),key=lambda x:x[1]) if s not in o]
print('== ours only'); [print(hex(a),repr(s)[:150]) for s,a in sorted(o.items(),key=lambda x:x[1]) if s not in r]
