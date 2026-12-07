# so13.py <dll> [anchor]: whole-file same-offset bytes vs an anchor (default retail 1.3)
import sys
p=sys.argv[2] if len(sys.argv)>2 else '/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.3/gfx_d3d_mp_x86_s.dll'
a=open(p,'rb').read()
b=open(sys.argv[1],'rb').read()
n=sum(x==y for x,y in zip(a,b))
print(n, '%.3f%%' % (100.0*n/len(a)))
