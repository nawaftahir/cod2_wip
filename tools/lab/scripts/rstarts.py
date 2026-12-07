import sys
d=open('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll','rb').read()
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
st=[va for va in range(lo,hi,16) if va==lo or d[va-0x10000000-1]==0xcc]
for a,b in zip(st,st[1:]+[hi]): print(hex(a),hex(b-a))
