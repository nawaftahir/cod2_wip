# dwalk.py <start> <end> <delta>: alignment steps, treating image pointers as wildcards
import sys,struct
R=open('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll','rb').read()
O=open('/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02/gfx.dll','rb').read()
B=0x10000000
def norm(buf,a,n):
  out=[]
  for i in range(0,n,4):
    v=struct.unpack_from('<I',buf,a-B+i)[0]
    out.append('P' if 0x10000000<=v<0x10800000 else v)
  return out
def eq(r,o,n): return norm(R,r,n)==norm(O,o,n)
r=int(sys.argv[1],16); end=int(sys.argv[2],16); d=int(sys.argv[3])
while r<end:
  while r<end and eq(r,r+d,16): r+=16
  for k in range(-1200,1201,4):
    if eq(r,r+k,64) and any(norm(R,r,64)): break
  else: r+=4; continue
  if k!=d: print(hex(r),d,'->',k); d=k
  else: r+=4
