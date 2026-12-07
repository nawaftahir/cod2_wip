import re,sys
src=open(sys.argv[1]).read().split('\n')
order={}
for l in open('/tmp/rbb_order.txt'):
    r,o,q=l.split(); m=re.match(r'\?(\w+)@@',q); order.setdefault(m.group(1),int(r,16))
for l in open(sys.argv[2]):
    f=l.rstrip('\n').split('\t')
    if len(f)>2 and 'rb_backend' in f[0]:
        m=re.match(r'\?(\w+)@@',f[1])
        if m and f[2]!='-': order.setdefault(m.group(1),int(f[2],16))
# split into top-level chunks
chunks=[];cur=[];depth=0;inpp=False
for line in src:
    cur.append(line)
    code=re.sub(r'//.*|"(\\.|[^"\\])*"|\'(\\.|[^\'\\])*\'','',line)
    depth+=code.count('{')-code.count('}')
    if depth==0 and code.strip().endswith(('}', '};',';')) :
        chunks.append(cur);cur=[]
if cur: chunks.append(cur)
for i in range(1,len(chunks)):
    while chunks[i] and (chunks[i][0].startswith('#pragma optimize("", on)') or chunks[i][0].strip()==''):
        chunks[i-1].append(chunks[i].pop(0))
def fname(ch):
    body='\n'.join(ch)
    if '{' not in body: return None
    head=body[:body.index('{')]
    head=re.sub(r'//[^\n]*|#[^\n]*','',head)
    if re.search(r'^\s*(struct|class|union|enum|typedef|namespace|extern "C")\b',head,re.M) or '=' in head: return None
    m=re.findall(r'(\w+)\s*\(',head)
    return m[0] if m and m[0] not in ('__declspec',) else (m[1] if len(m)>1 else None)
info=[(ch,fname(ch)) for ch in chunks]
fidx=[i for i,(c,n) in enumerate(info) if n]
# key: retail VA, unbound inherit predecessor key
keys={};last=0;sub=0
for i in fidx:
    n=info[i][1]
    pin=re.search(r'PINNED (100[0-9a-f]{5})','\n'.join(info[i][0]))
    if n not in order and pin: order[n]=int(pin.group(1),16)
    if n in order: last=order[n];sub=0;keys[i]=(last,0)
    else: sub+=1;keys[i]=(last,sub)
new=sorted(fidx,key=lambda i:(keys[i],i))
out=list(info)
for slot,i in zip(fidx,new): out[slot]=info[i]
def pure(ch):
    t='\n'.join(l for l in ch if not l.strip().startswith(('//','#'))).strip()
    if not t: return False
    if re.match(r'(struct|union|enum|typedef|extern)\b',t) and not re.match(r'extern\s+"C"',t): return '=' not in t.split('{')[0] or t.startswith('typedef')
    return '(' in t and t.endswith(');') and '{' not in t and '=' not in t
first=fidx[0]
hoist=[x for x in out[first:] if x[1] is None and pure(x[0])]
rest=[x for x in out[first:] if not (x[1] is None and pure(x[0]))]
out=out[:first]+hoist+rest
if '-n' in sys.argv:
    for i in fidx: print(info[i][1],keys[i])
    sys.exit()
open(sys.argv[1],'w').write('\n'.join(l for c,n in out for l in c))
