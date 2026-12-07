import sys,struct
R='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/1.0/gfx_d3d_mp_x86_s.dll'
def secs(d):
    pe=struct.unpack_from('<I',d,0x3c)[0];n=struct.unpack_from('<H',d,pe+6)[0];o=pe+24+struct.unpack_from('<H',d,pe+20)[0]
    r=[]
    for i in range(n):
        nm,vs,va,rs,rp=struct.unpack_from('<8sIIII',d,o+40*i);r.append((nm.rstrip(b'\0').decode(),vs,va,rs,rp))
    return r
a=open(sys.argv[1],'rb').read();b=open(R,'rb').read()
same=sum(1 for x,y in zip(a,b) if x==y)
print('whole-file same-offset %d / %d = %.2f%%  (ours %d B)'%(same,len(b),100*same/len(b),len(a)))
tot=0
for (n,vs,va,rs,rp),(n2,vs2,va2,rs2,rp2) in zip(secs(a),secs(b)):
    k=min(rs,rs2);eq=sum(1 for x,y in zip(a[rp:rp+k],b[rp2:rp2+k]) if x==y);tot+=eq
    print('  %-8s vsize ours %#x retail %#x  raw@ %#x/%#x  secrel-eq %d'%(n,vs,vs2,rp,rp2,eq))
print('section-relative total',tot)
