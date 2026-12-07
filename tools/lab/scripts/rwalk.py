# rwalk.py <start> <end> <delta>: print where retail/ours .rdata alignment steps
import sys
R=open('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll','rb').read()
O=open('/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/workspace/build/codex_boundsoutside_1016_02/gfx.dll','rb').read()
B=0x10000000; r=int(sys.argv[1],16); end=int(sys.argv[2],16); d=int(sys.argv[3])
while r<end:
  while r<end and R[r-B:r-B+16]==O[r-B+d:r-B+d+16]: r+=16
  for k in range(-800,801,4):
    if O[r-B+k:r-B+k+48]==R[r-B:r-B+48]: break
  else: r+=4; continue
  if k!=d: print(hex(r),d,'->',k); d=k
  else: r+=4
