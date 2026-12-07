# mapdiff.py <mapA> <mapB>: functions whose span (to next symbol) changed between two builds
import re,sys
def sizes(p):
    fs=[]
    for l in open(p,errors='replace'):
        m=re.match(r'\s*0001:\S+\s+(\S+)\s+([0-9a-f]{8})\s+f',l)
        if m: fs.append((int(m.group(2),16),m.group(1)))
    fs.sort(); return {n:b[0]-a for (a,n),b in zip(fs,fs[1:]) if b[0]<0x10062200}
a,b=sizes(sys.argv[1]),sizes(sys.argv[2])
for n in sorted(set(a)|set(b)):
    if a.get(n)!=b.get(n): print(f'{a.get(n)} -> {b.get(n)} {n[:70]}')
