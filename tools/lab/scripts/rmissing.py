# rmissing.py: retail fn bodies (int3-delimited, game .text) whose address-masked bytes occur nowhere in our .text
import pefile,struct,json
W='/home/nawaf/cod2/test/dev/cod2_wip/.worktrees/gfx-one/'
B=W+'workspace/build/codex_boundsoutside_1016_02/'
def mask(d):
    d=bytearray(d)
    i=0
    while i<len(d)-3:
        v=struct.unpack_from('<I',d,i)[0]
        if 0x10000000<=v<0x10800000: d[i:i+4]=b'\0\0\0\0'; i+=4
        else: i+=1
    return bytes(d)
def calls_masked(d):
    d=bytearray(d)
    for i in range(len(d)-4):
        if d[i]==0xe8: d[i+1:i+5]=b'\0\0\0\0'
    return bytes(d)
r=pefile.PE(W+'../../binaries/windows/1.0/gfx_d3d_mp_x86_s.dll');o=pefile.PE(B+'gfx.dll')
rd=r.sections[0].get_data();od=o.sections[0].get_data();base=0x10001000
om=calls_masked(mask(od))
bind=json.load(open(B+'bind.json'));rn={int(v['t'],16):n for n,v in bind.items() if v.get('t')}
starts=[i for i in range(0,0x61200,16) if rd[i]!=0xcc and (i==0 or rd[i-1]==0xcc)]
tot=0
for s,e in zip(starts,starts[1:]):
    body=rd[s:e].rstrip(b'\xcc')
    if len(body)<4: continue
    k=calls_masked(mask(body))
    if om.find(k)<0:
        print(f'{base+s:08x} {len(body):5d} {rn.get(base+s,"")[:60]}'); tot+=e-s
print('total',hex(tot))
