# linecmp.py FN [FN...]: Mac STABS line table vs our source for one gfx fn.
# Per Mac source line (sorted = source order): calls and immediates found in its code.
# Then our statements in source order with the calls they make, and the call-order diff.
import struct,sys,re,os,subprocess,capstone
sys.argv,fns=[sys.argv[0],''],sys.argv[1:]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'maclines.py')).read().split("if __name__")[0])
BINS=os.environ['MACBINS'].split(':') if os.environ.get('MACBINS') else [os.path.expanduser(p) for p in ('~/cod2/test/Refrences/CoD2x/bin/mac/Call of Duty 2 Multiplayer 1.3',
  '~/cod2/test/dev/refrences/Call of Duty 2 Mac Demo/Call of Duty 2 Demo/Call of Duty 2 Demo.app/Contents/MacOS/Call of Duty 2')]
SRC=os.environ.get('SRC',os.path.expanduser('~/cod2/test/dev/cod2_wip/.worktrees/gfx-l6/workspace/work/src'))
cs=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_32)
def load(path):
  global d
  d=open(path,'rb').read()
  off=[o for ct,o in slices() if ct==7] or [0]; o=off[0]
  segs=[]; n=struct.unpack_from('<I',d,o+16)[0]; p=o+28
  for _ in range(n):
    c,s=struct.unpack_from('<II',d,p)
    if c==1:
      va,vs,fo,fs=struct.unpack_from('<IIII',d,p+24); segs.append((va,vs,o+fo,fs))
    p+=s
  names={}; syms=[]; stubs=[]; ind=None
  n=struct.unpack_from('<I',d,o+16)[0]; p=o+28
  for _ in range(n):
    c,sz=struct.unpack_from('<II',d,p)
    if c==2:
      so_,ns,st,ss=struct.unpack_from('<IIII',d,p+8)
      for i in range(ns):
        sx=struct.unpack_from('<I',d,o+so_+12*i)[0]; syms.append(d[o+st+sx:d.index(b'\0',o+st+sx)].decode('latin1'))
    if c==0xb: ind=struct.unpack_from('<II',d,p+56)
    if c==1:
      nsec=struct.unpack_from('<I',d,p+48)[0]
      for k in range(nsec):
        q=p+56+68*k; addr,size=struct.unpack_from('<II',d,q+32); flags,r1,r2=struct.unpack_from('<III',d,q+56)
        if flags&0xff==8 and r2: stubs.append((addr,size,r1,r2))
    p+=sz
  for addr,size,r1,r2 in stubs:
    for k in range(size//r2):
      si=struct.unpack_from('<I',d,o+ind[0]+4*(r1+k))[0]
      if si<len(syms): names[addr+k*r2]=syms[si].lstrip('_')
  for ty,desc,val,nm in entries(o):
    if ty in (0x0e,0x0f) and nm: names[val]=nm.lstrip('_')
    if ty==0x24 and nm: names.setdefault(val,base(nm))
  F={}; want={x.split('@')[-1].split(':')[0] for x in fns}
  for b,line,f,ls in funcs():
    if b in want and ls: F.setdefault(b,(line,f,ls))
  return segs,names,F
def code(segs,a,n):
  for va,vs,fo,fs in segs:
    if va<=a<va+fs: return d[fo+a-va:fo+a-va+n]
  return b''
def macinfo(fn):
  # FN@CALLER:lo-hi = inlined fn, take CALLER's lines lo..hi
  key0=fn.split('@')[-1].split(':')[0]
  for path in BINS:
    segs,names,F=load(path)
    if key0 in F: break
  else: return None
  line,f,ls=F[key0]; per={}
  if '@' in fn:
    lo,hi=map(int,fn.split(':')[1].split('-')); line=lo
    ls=[x if (x[2]==f and lo<=x[1]<=hi) else (x[0],x[1],'other') for x in ls]
  for i,(a,l,s) in enumerate(ls):
    e=ls[i+1][0] if i+1<len(ls) else a+64
    if e<=a or e-a>4096: e=a+64
    key=(l if s==f else -l)
    for ins in cs.disasm(code(segs,a,e-a),a):
      t=[]
      if ins.mnemonic=='call':
        try: tgt=int(ins.op_str,16); t.append('call '+names.get(tgt,hex(tgt)).split(':')[0][:40])
        except ValueError: t.append('call '+ins.op_str)
      else:
        if '[' not in ins.op_str and ins.mnemonic in ('mov','push','cmp','add','sub','imul','shl','sar','and'):
          m=re.search(r', (0x[0-9a-f]+|\d+)$',ins.op_str) or re.match(r'^(0x[0-9a-f]+|\d+)$',ins.op_str)
          if m and int(m.group(1),0)>1: t.append('#'+m.group(1))
      per.setdefault(key,[]).extend(t)
      if ins.mnemonic=='ret' and i+1==len(ls): break
  return line,f,ls,per,os.path.basename(path)
def ourfn(fn,fname):
  r=subprocess.run(['grep','-rlE','--include=*.cpp','--include=*.c','^[A-Za-z_].*\\b%s\\s*\\([^;]*$'%fn,SRC],capture_output=True,text=True).stdout.split()
  r.sort(key=lambda q:os.path.basename(q)!=fname)
  for p in r:
   L=open(p,encoding='latin1').read().split('\n')
   for i,s in enumerate(L):
    if re.match(r'^[A-Za-z_].*\b%s\s*\('%fn,s) and not s.rstrip().endswith(';') and any('{'==L[k].strip()[:1] for k in range(i+1,min(i+4,len(L)))):
      j=i; depth=0; out=[]; started=False
      while j<len(L):
        depth+=L[j].count('{')-L[j].count('}'); started|='{' in L[j]
        st=L[j].strip()
        if st and not st.startswith(('//','/*','*','{','}','#')) and j>i: out.append((j+1,st))
        if started and depth==0: break
        j+=1
      return out
  return []
for fn in fns:
  r=macinfo(fn)
  if not r: print('## %s: not in Mac line tables (inlined or absent)'%fn); continue
  line,f,ls,per,bn=r
  own=sorted(k for k in per if k>0)
  print('## %s  Mac %s L%d %s: %d own lines, %d inlined-file lines'%(fn,bn[:12],line,f.split('/')[-1],len(own),len([k for k in per if k<0])))
  for k in own: print('  M+%-4d %s'%(k-line,' '.join(dict.fromkeys(per[k]))[:150]))
  ours=ourfn(fn.split('@')[0],f.split('/')[-1])
  print('  ours: %d statement lines'%len(ours))
  for ln,st in ours: print('  O%-5d %s'%(ln,st[:150]))
  mc=[c for k in own for c in dict.fromkeys(per[k]) if c.startswith('call')]
  oc=[]
  for ln,st in ours:
    for m in re.findall(r'\b([A-Za-z_]\w*)\s*\(',st):
      if m not in ('if','for','while','switch','return','sizeof'): oc.append(m)
  mcn=[c.split()[1] for c in mc]
  print('  Mac call order :',' '.join(mcn))
  print('  our call order :',' '.join(oc))
