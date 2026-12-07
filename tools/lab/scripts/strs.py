import sys
d=open(sys.argv[1],'rb').read();lo=int(sys.argv[2],16);hi=int(sys.argv[3],16)
o=lo-0x10000000-0x10c000+0x10c000
# rdata raw == va-base for this file layout (raw@0x10c000 == rva 0x10c000)
o=lo-0x10000000
i=o
while i<hi-0x10000000:
    j=d.index(b'\0',i)
    if j>i: print(hex(i+0x10000000),d[i:j][:60])
    i=j+1
