import sys,struct,pefile
f=sys.argv[1]; lo=int(sys.argv[2],16); hi=int(sys.argv[3],16)
d=open(f,'rb').read(); p=pefile.PE(data=d)
for a in range(lo,hi,16):
    o=p.get_offset_from_rva(a-0x10000000)
    fl=struct.unpack('<4f',d[o:o+16])
    print(hex(a),d[o:o+16].hex(),' '.join('%.4g'%x for x in fl))
