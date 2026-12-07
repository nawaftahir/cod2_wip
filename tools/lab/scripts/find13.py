# find13.py UMLIST: for each 1.0 retail fn (va size name) find its masked bytes in 1.3 gfx .text
import pefile,re,sys
B='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/'
def load(v):
    p=pefile.PE(v if v.endswith('.dll') else B+v+'/gfx_d3d_mp_x86_s.dll');s=p.sections[0]
    relocs=set()
    for blk in p.DIRECTORY_ENTRY_BASERELOC:
        for e in blk.entries:
            if e.type: relocs.add(e.rva)
    return p.OPTIONAL_HEADER.ImageBase+s.VirtualAddress,s.get_data()[:s.Misc_VirtualSize],relocs,s.VirtualAddress
import os
OURS=os.environ.get('OURS')
b0,t0,r0,v0=load(OURS or '1.0');b3,t3,r3,v3=load('1.3')
def masked(t,base_rva,relocs,off,n):
    b=bytearray(t[off:off+n])
    for i in range(n):
        if base_rva+off+i in relocs: b[i:i+4]=b'....'
    for i in range(n-4):
        if b[i] in (0xe8,0xe9) and b[i+1:i+5]!=b'....': b[i+1:i+5]=b'....'
    b=bytes(b).rstrip(b'\xcc\x90')
    return bytes(b)
m3=masked(t3,v3,r3,0,len(t3))
for line in open(sys.argv[1]):
    f=line.split()
    if len(f)<6 or f[0].startswith('#'): continue
    va=int(f[0],16);n=int(f[1]);off=va-b0
    pat=masked(t0,v0,r0,off,n)
    rx=re.escape(pat).replace(re.escape(b'....'),b'....')
    hits=[m.start() for m in re.finditer(rx,m3,re.S)]
    print(f[0],n,f[5],'SAME@'+hex(b3+hits[0]) if hits else 'changed')
