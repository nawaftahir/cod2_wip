# orphans.py: uncalled functions in our dll whose (address-masked) start matches no 16-aligned retail start
import pefile,re,struct
W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/'
B=W+'workspace/build/codex_boundsoutside_1016_02/'
o=pefile.PE(B+'gfx.dll');r=pefile.PE(W+'../../binaries/windows/1.0/gfx_d3d_mp_x86_s.dll')
ob=0x10001000
def mask(d):
    d=bytearray(d)
    for i in range(len(d)-3):
        v=struct.unpack_from('<I',d,i)[0]
        if 0x10000000<=v<0x10800000: d[i:i+4]=b'\0\0\0\0'
    return bytes(d)
od=o.sections[0].get_data();rd=r.sections[0].get_data()
tg=set(ob+i+5+struct.unpack('<i',od[i+1:i+5])[0] for i in range(len(od)-5) if od[i] in (0xe8,0xe9))
allo=bytes(o.__data__)
N=10
rs=set()
for i in range(0,len(rd)-16,16):
    rs.add(mask(rd[i:i+16])[:N])
fs=[]
for l in open(B+'gfx.map',errors='replace'):
    m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f\s+(i\s+)?(\S+)',l)
    if m: fs.append((int(m.group(2),16),m.group(1),m.group(4)))
fs.sort();tot=0
for (a,n,obj),(a2,_,_) in zip(fs,fs[1:]):
    if a<ob or a2-a>0x400 or a in tg or struct.pack('<I',a) in allo: continue
    body=od[a-ob:a2-ob]
    if mask(body[:16])[:N] not in rs: print(hex(a),a2-a,n[:60],obj); tot+=a2-a
print('total',hex(tot))
