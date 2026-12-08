# macho.py <file> [ppc|i386] -> fns: list of (addr,size,name,srcfile,nparams,nlocals)
import struct,sys,re,subprocess,collections
def load(path,arch='i386'):
    d=open(path,'rb').read(); off=0
    if d[:4]==b'\xca\xfe\xba\xbe':
        for i in range(struct.unpack_from('>I',d,4)[0]):
            c,_,o,_,_=struct.unpack_from('>IIIII',d,8+20*i)
            if c==(7 if arch=='i386' else 18): off=o
    e='<' if d[off:off+4]==b'\xce\xfa\xed\xfe' else '>'
    n=struct.unpack_from(e+'I',d,off+16)[0]; p=off+28; secs=[]
    for _ in range(n):
        cmd,sz=struct.unpack_from(e+'II',d,p)
        if cmd==2: so,ns,st,ss=struct.unpack_from(e+'IIII',d,p+8)
        if cmd==1:
            for k in range(struct.unpack_from(e+'I',d,p+48)[0]):
                q=p+56+68*k; a,s,o=struct.unpack_from(e+'III',d,q+32); secs.append((d[q:q+16].strip(b'\0').decode(),a,s,off+o))
        p+=sz
    fns=[];ext=[];dirn='';cur='';f=None
    for i in range(ns):
        x,t,sec,desc,val=struct.unpack_from(e+'IBBHI',d,off+so+12*i)
        z=off+st+x; s=d[z:d.find(b'\0',z)].decode('latin1') if x else ''
        if t==0x64:
            if s.endswith('/'): dirn=s
            elif s: cur=s if s.startswith('/') else dirn+s
        elif t==0x24:
            if s: f=[val,0,s.split(':')[0],cur,0,0]; fns.append(f)
            elif f: f[1]=val; f=None
        elif t in(0xa0,0x80,0x40) and f: f[4 if t==0xa0 else 5]+=1
        elif t&0xe0==0 and t&0xe==0xe: ext.append((val,s,sec))
    return dict(data=d,secs=secs,fns=fns,ext=ext,end=e)
def rel(p):
    m=re.search(r'/(?:PC|Mac)/(.*)',p); return (m.group(1) if m else p.split('/')[-1])
if __name__=='__main__':
    r=load(sys.argv[1],*(sys.argv[2:3])); F=r['fns']; print('fns',len(F),'bytes',sum(f[1] for f in F),'with params',sum(f[4]>0 for f in F),'locals',sum(f[5]>0 for f in F),'ext syms',len(r['ext']),[s[:3] for s in r['secs']][:3])
    c=collections.Counter();b=collections.Counter();fl=collections.defaultdict(set)
    for f in F: g=rel(f[3]).split('/')[0] if '/' in rel(f[3]) else '(none)'; c[g]+=1; b[g]+=f[1]; fl[g].add(f[3])
    for g,k in b.most_common(34): print('  %-22s files %3d fns %5d bytes %7d'%(g,len(fl[g]),c[g],k))
