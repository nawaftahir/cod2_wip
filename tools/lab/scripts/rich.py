import sys,struct
d=open(sys.argv[1],'rb').read()
e=d.find(b'Rich',0,0x400); key=d[e+4:e+8]
k=struct.unpack('<I',key)[0]
s=d.find(struct.pack('<I',0x536e6144^k),0,e)
vals=[struct.unpack('<I',d[i:i+4])[0]^k for i in range(s,e,4)]
for i in range(4,len(vals),2):
    pid=vals[i]>>16; bld=vals[i]&0xffff; print('prod %3d build %5d count %d'%(pid,bld,vals[i+1]))
