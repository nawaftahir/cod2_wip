# roots.py [bind.json]: rank unmatched callees by how many call-blocked fns (transitive) wait on them
import json,sys,collections
d=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'workspace/build/codex_boundsoutside_1016_02/bind.json'))
deps={k:[w[5:] for w in v['why'] if w.startswith('call ')] for k,v in d.items() if v['why']}
own={k for k,v in d.items() if any(not w.startswith('call ') for w in v['why'])}
rev=collections.defaultdict(set)
for k,cs in deps.items():
    for c in cs: rev[c].add(k)
def up(r):
    seen=set();st=[r]
    while st:
        for p in rev[st.pop()]:
            if p not in seen and p not in own: seen.add(p);st.append(p)
    return seen
roots=[(len(up(r)),r) for r in set(rev) if r in own or r not in d]
for n,r in sorted(roots,reverse=True)[:25]: print(n,r,d.get(r,{}).get('why',['?'])[:2])
