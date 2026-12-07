# macset.py: per gfx TU, Mac Steam MP STABS function names vs our map names.
import re,sys,subprocess,collections
mac=collections.defaultdict(list); cur=None
for l in open(__import__('os').path.expanduser('~/cod2/lab/tn/out/steam_mp.txt')):
    if l.startswith('SO '):
        f=l[3:].strip()
        if not f.endswith('/'): cur=f.rsplit('.',1)[0]
    elif l.startswith('FN ') and cur: mac[cur].append(l[3:].strip())
def dm(n): return re.sub(r'\(.*','',subprocess.run(['c++filt','-_'],input=n,capture_output=True,text=True).stdout.strip()).lstrip('_')
ours=collections.defaultdict(set)
for l in open('workspace/build/codex_boundsoutside_1016_02/gfx.map'):
    t=l.split()
    if len(t)>=4 and t[0].startswith('0001:') and t[-1].endswith('.obj'):
        n=t[1]; s2=re.match(r'\?([A-Za-z_0-9]+)@',n); ours[t[-1][:-4].split(':')[-1]].add(s2.group(1) if s2 else n.lstrip('_'))
allours=set().union(*ours.values())
for tu in sorted(ours):
    if tu not in mac: continue
    names=[dm(n) for n in mac[tu]]
    miss=[n for n in names if n not in ours[tu]]
    elsewhere=[n for n in miss if n in allours]
    absent=[n for n in miss if n not in allours]
    if absent or elsewhere: print(f"{tu}: mac {len(names)} ours {len(ours[tu])} ABSENT {absent} ELSEWHERE {elsewhere}")
