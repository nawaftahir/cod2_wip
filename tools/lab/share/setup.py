import sys,os,re,json,shutil,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from mg import *
E=S+'/gfx_d3d/engine/'; O=S+'/gfx_d3d/oc/'
# 1 proven names in the client
P=[l.split() for l in open('/tmp/ev/pairs.txt')]; rx=re.compile(r'\b('+'|'.join(a for a,_ in P)+r')\b'); D=dict(P)
for p,ds,fs in os.walk(S):
    if '/gfx_d3d' in p or '/libwww' in p: continue
    for f in fs:
        if f.endswith(('.cpp','.h','.c','.inl')):
            q=p+'/'+f; s=rd(q); n=rx.sub(lambda m:D[m.group(1)],s)
            if n!=s: wr(q,n); print('names',q[len(S)+1:])
subprocess.run('git add -A && git -c user.name=Nawaf -c user.email=n@local commit -qm names',shell=True)
pairs=[]
def pair(c,g):
    a=rd(S+'/'+c); b=rd(g).replace('"../server/server.h"','"../server_mp/server.h"')
    if a!=b: wr(SD+'/c/'+c,a); wr(SD+'/g/'+c,b); pairs.append(c)
for root,pre in((E,''),(O,'oc/')):
    for p,ds,fs in os.walk(root):
        for f in fs:
            g=p+'/'+f; r=g[len(root):]
            if r in('qcommon/common.cpp','universal/surfaceflags.cpp'): continue
            c=pre+r.replace('server/server.h','server_mp/server.h')
            if f.startswith('empty_'): 
                if not os.path.exists(S+'/'+c): shutil.copy(S+'/unknown/empty_1.cpp',S+'/'+c)
                continue
            if os.path.exists(S+'/'+c): pair(c,g)
            else: shutil.copy(g,S+'/'+c); print('new',c)
wr(S+'/gfx_d3d/common.cpp',rd(E+'qcommon/common.cpp').replace('"../../r_local.h"','"r_local.h"'))
shutil.rmtree(E); shutil.rmtree(O)
json.dump(sorted(pairs),open(SD+'/pairs.json','w'))
HH={f:hunks(rd(SD+'/c/'+f).splitlines(1),rd(SD+'/g/'+f).splitlines(1)) for f in sorted(pairs)}
st={'%s#%d'%(f,k):'I' for f,H in HH.items() for k in range(sum(e[0]=='h' for e in H))}
json.dump(st,open(SD+'/st.json','w')); put(HH,st)
for f,H in HH.items(): print(f,sum(e[0]=='h' for e in H))
m=rd(R+'/gfx.mk')
m=m.replace('gfx_d3d/engine/qcommon/common.cpp \\','gfx_d3d/common.cpp \\').replace('\tgfx_d3d/engine/','\t').replace('gfx_d3d\\\\oc','oc').replace('src\\\\gfx_d3d\\\\engine','src')
m=m.replace('# gfx_d3d/engine: the shared engine files as the DLL compiles them.\n# gfx_d3d/engine/unknown/','# universal/: shared with the client; GFX_DLL marks the lines only one of the two binaries has.\n# unknown/')
m=m.replace('/DGFX_VERSION','/DGFX_DLL /DGFX_VERSION').replace('/I.\\\\server ','/I.\\\\server_mp ')
i=m.index('build/gfx/obj/gfx_d3d/%.obj:'); j=m.index('$(REL): $(OBJS) gfx.mk')
m=m[:i]+r'''# header dependencies from /showIncludes (system headers skipped)
deps = awk '/including file:/{sub(/.*including file: */,""); gsub(/\\/,"/"); if ($$0 ~ /^[zZ]:\/(opt|dxsdk)/) next; \
	sub(/^[zZ]:\/w\/src\//,"src/"); sub(/^(\.\/)+/,"src/"); while (sub(/\/[^\/.][^\/]*\/\.\.\//,"/")); \
	sub(/\/headers\/pc\//,"/headers/PC/"); sub(/\/headers\/mac\//,"/headers/Mac/"); \
	sub(/\/effectscore\//,"/EffectsCore/"); \
	print "$@: " $$0; print $$0 ":"}' $@.log > $@.d

-include $(OBJS:=.d)

build/gfx/obj/gfx_d3d/%.obj: src/gfx_d3d/%.cpp
	@mkdir -p $(dir $@)
	@$(CL) $(CFLAGS) /showIncludes /Fd$(call W,$@).pdb /Fo$(call W,$@) $(call W,$<) > $@.log 2>&1 || (grep -v including $@.log; false)
	@$(deps)

build/gfx/obj/jpeg-6b/%.obj: src/jpeg-6b/%.c $(wildcard src/jpeg-6b/*.h)
	@mkdir -p $(dir $@)
	@$(CL) /nologo /c /O2 /GL /MT /TC /DNDEBUG /DWIN32 /DNO_GETENV /Zi /Fd$(call W,$@).pdb /IZ:\\w\\src\\jpeg-6b /Fo$(call W,$@) $(call W,$<) > $@.log 2>&1 || (cat $@.log; false)

build/gfx/obj/%.obj: src/%.cpp
	@mkdir -p $(dir $@)
	@cd src && $(CL) $(CLFLAGS) /showIncludes /Fd$(call W,$@).pdb /Fo$(call W,$@) .\\$(call win,$*.cpp) > ../$@.log 2>&1 || (grep -v including ../$@.log; false)
	@$(deps)

'''+m[j:]
wr(R+'/gfx.mk',m)
