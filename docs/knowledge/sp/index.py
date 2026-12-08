# Pair CoD2SP_s.exe (1.3 build) functions with names: equal code vs MP 1.3, shared strings vs Steam Mac SP, then file order between anchors.
import sys,re,bisect,hashlib,collections,pefile,capstone,os
sys.path.insert(0,os.path.dirname(__file__)); import macho
W='/home/nawaf/cod2/test/dev/'; BIN=W+'cod2_wip/binaries/windows/'
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32); cs.detail=True
def cstr(d,o):
    e=d.find(b'\0',o,o+400); s=d[o:e] if e>o else b''
    return s.decode('latin1') if len(s)>=5 and all(32<=c<127 or c in(9,10) for c in s) else None
def win(p):
    pe=pefile.PE(p,fast_load=True); B=pe.OPTIONAL_HEADER.ImageBase; im=pe.get_memory_mapped_image(); t=pe.sections[0]; a0=t.VirtualAddress; d=im[a0:a0+t.Misc_VirtualSize]; hi=B+pe.OPTIONAL_HEADER.SizeOfImage
    ch=[0]+[i for i in range(16,len(d),16) if d[i-1] in(0xcc,0x90,0xc3) or d[i-3]==0xc2]
    out=[]
    for a,b in zip(ch,ch[1:]+[len(d)]):
        c=d[a:b].rstrip(b'\xcc\x90')
        if len(c)<5: continue
        o=bytearray(c); S=set(); calls=[]; T=set()
        for i in cs.disasm(c,0):
            e=i.encoding;q=i.address
            if (i.opcode[0] in(0xe8,0xe9) or(i.opcode[0]==0xf and 0x80<=i.opcode[1]<0x90)) and e.imm_size==4:
                tg=q+i.size+int.from_bytes(c[q+e.imm_offset:q+e.imm_offset+4],'little',signed=True)
                if not 0<=tg<len(c):
                    o[q+e.imm_offset:q+e.imm_offset+4]=b'\0'*4
                    if i.opcode[0]==0xe8: calls.append(B+a0+a+tg)
                continue
            for off,sz in((e.disp_offset,e.disp_size),(e.imm_offset,e.imm_size)):
                if off and sz==4:
                    v=int.from_bytes(c[q+off:q+off+4],'little')
                    if B<=v<hi:
                        o[q+off:q+off+4]=b'\0'*4; T.add(v-B-a0-a) if 0<=v-B-a0-a<len(c) else 0; s=cstr(im,v-B)
                        if s: S.add(s)
        for q in T: # switch tables inside the function
            while q+4<=len(c) and B+a0+a<=int.from_bytes(c[q:q+4],'little')<B+a0+a+len(c): o[q:q+4]=b'\0'*4; q+=4
        out.append(dict(a=B+a0+a,n=len(c),h=hashlib.md5(bytes(o)).digest(),s=S,c=calls,name='',src='',how=''))
    return out
def mapnames(p):
    r={}
    for l in open(p,errors='replace'):
        m=re.match(r'\s+0001:[0-9a-f]{8}\s+(\S+)\s+([0-9a-f]{8})\s+f?\s*i?\s*(\S+)\s*$',l)
        if m: r.setdefault(int(m.group(2),16),(m.group(1),m.group(3)))
    return r
def mac(p):
    r=macho.load(p); d=r['data']; tx=[s for s in r['secs'] if s[0]=='__text'][0]; st=[s for s in r['secs'] if s[0] in('__cstring','__const','__data')]
    f=[]
    for k,(a,n,nm,src,_,_) in enumerate(r['fns']):
        c=d[tx[3]+a-tx[1]:tx[3]+a-tx[1]+n]; S=set()
        for i in range(0,len(c)-3):
            v=int.from_bytes(c[i:i+4],'little')
            for _,sa,sn,so in st:
                if sa<=v<sa+sn:
                    if v==sa or d[so+v-sa-1]==0:
                        s=cstr(d,so+v-sa)
                        if s: S.add(s)
                    break
        f.append(dict(k=k,n=n,name=nm,src=macho.rel(src),s=S))
    return f
if __name__=='__main__':
    sp=win(BIN+'1.2/CoD2SP_s.exe'); mp=win(BIN+'1.3/CoD2MP_s.exe'); mn=mapnames(sys.argv[1]); mc=mac(W+'refrences/Call of Duty 2.app/Contents/MacOS/Call of Duty 2')
    hs=collections.defaultdict(list)
    for x in mp: hs[x['h']].append(x)
    n1=0
    sh=collections.Counter(x['h'] for x in sp)
    for x in sp:
        m=hs.get(x['h'])
        if m: x['how']='same'; 
        if m and len(m)==1 and sh[x['h']]==1 and m[0]['a'] in mn and x['n']>=12: x['name'],x['src']=mn[m[0]['a']]; n1+=1
    ms=collections.defaultdict(list); ws=collections.defaultdict(list)
    for y in mc:
        for s in y['s']: ms[s].append(y)
    for x in sp:
        for s in x['s']: ws[s].append(x)
    vote=collections.defaultdict(collections.Counter)
    for s,L in ws.items():
        if len(L)==1 and len(ms.get(s,()))==1: vote[L[0]['a']][ms[s][0]['k']]+=1
    n2=0; used=collections.Counter(v.most_common(1)[0][0] for v in vote.values())
    for x in sp:
        v=vote.get(x['a'])
        if v:
            k,c=v.most_common(1)[0]
            if c*2>sum(v.values()) and used[k]==1:
                x['mac']=mc[k]; 
                if not x['name']: x['name'],x['src'],x['how']=mc[k]['name'],mc[k]['src'],x['how'] or 'string'; n2+=1
    tot=sum(x['n'] for x in sp); g=lambda f:sum(x['n'] for x in sp if f(x))
    print('chunks',len(sp),'bytes',tot,'| same as MP 1.3 %.1f%%'%(100*g(lambda x:x['how']=='same')/tot),'| named via MP',n1,'via Mac strings',n2,'| named bytes %.1f%%'%(100*g(lambda x:x['name'])/tot))
    # between two named neighbours from the same file, the gap belongs to that file
    last=None; idx=[i for i,x in enumerate(sp) if x['src']]; norm=lambda s:re.sub(r'\.(obj|cpp|c)$','',s.split('/')[-1].split(':')[-1])
    for i,j in zip(idx,idx[1:]):
        if norm(sp[i]['src'])==norm(sp[j]['src']):
            for k in range(i+1,j): sp[k]['tu']=norm(sp[i]['src'])
    for i in idx: sp[i]['tu']=norm(sp[i]['src'])
    print('source file known for %.1f%% of bytes'%(100*g(lambda x:x.get('tu'))/tot))
    with open(os.path.dirname(os.path.abspath(__file__))+'/sp13_index.tsv','w') as f:
        f.write('addr\tsize\tstatus\tfile\tname\n')
        for x in sp: f.write('%08x\t%d\t%s\t%s\t%s\n'%(x['a'],x['n'],x['how'],x.get('tu',''),x['name']))
    b=collections.Counter();s=collections.Counter()
    for x in sp: b[x.get('tu','?')]+=x['n']; s[x.get('tu','?')]+=x['n']*(x['how']=='same')
    for t,n in b.most_common(45): print('   %-26s %7d  same as MP %3d%%'%(t,n,100*s[t]/n))
