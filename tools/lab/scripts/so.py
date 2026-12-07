# so.py <dll>: whole-file same-offset bytes vs the retail anchor
import sys
a=open('/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll','rb').read()
b=open(sys.argv[1],'rb').read()
print(sum(x==y for x,y in zip(a,b)))
