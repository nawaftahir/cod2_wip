import sys,pefile,re
d=open(sys.argv[1],'rb').read(); p=pefile.PE(data=d); lo=int(sys.argv[2],16); n=int(sys.argv[3],16)
o=p.get_offset_from_rva(lo-0x10000000); blk=d[o:o+n]
for m in re.finditer(rb'[\x20-\x7e]{4,}',blk): print(hex(lo+m.start()), m.group()[:50].decode())
