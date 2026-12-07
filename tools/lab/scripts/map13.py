# map13.py MAP DLL: map each .text fn of our build to retail 1.3 (masked), print va size 13va delta name obj
import pefile,re,sys
B='/home/nawaf/cod2/test/dev/cod2_wip/binaries/windows/'
def load(v):
    p=pefile.PE(v if v.endswith('.dll') else B+v+'/gfx_d3d_mp_x86_s.dll');s=p.sections[0]
    relocs=set()
    for blk in p.DIRECTORY_ENTRY_BASERELOC:
        for e in blk.entries:
            if e.type: relocs.add(e.rva)
    return p.OPTIONAL_HEADER.ImageBase+s.VirtualAddress,s.get_data()[:s.Misc_VirtualSize],relocs,s.VirtualAddress
def masked(t,base_rva,relocs,off,n):
    b=bytearray(t[off:off+n])
    for i in range(n):
        if base_rva+off+i in relocs: b[i:i+4]=b'....'
    for i in range(n-4):
        if b[i] in (0xe8,0xe9) and b[i+1:i+5]!=b'....': b[i+1:i+5]=b'....'
    b=bytes(b).rstrip(b'\xcc\x90')
    return bytes(b)
b0,t0,r0,v0=load(sys.argv[2]);b3,t3,r3,v3=load('1.3')
m3=masked(t3,v3,r3,0,len(t3))
fs=[]
for l in open(sys.argv[1]):
    f=l.split()
    if len(f)>=4 and f[0].startswith('0001:') and len(f[2])==8:
        fs.append((int(f[2],16),f[1],f[-1]))
fs=sorted(set(fs))
end=b0+len(t0); last=0
for i,(va,nm,ob) in enumerate(fs):
    n=(fs[i+1][0] if i+1<len(fs) else end)-va
    pat=masked(t0,v0,r0,va-b0,n)
    if len(pat)<1: print(hex(va),n,'-','-',nm,ob); continue
    rx=re.escape(pat).replace(re.escape(b'....'),b'....')
    hits=[m.start()+b3 for m in re.finditer(rx,m3,re.S)]
    if hits:
        h=min(hits,key=lambda x:abs(x-va-last)); last=h-va
        print(hex(va),n,hex(h),last,nm,ob)
    else: print(hex(va),n,'-','-',nm,ob)
