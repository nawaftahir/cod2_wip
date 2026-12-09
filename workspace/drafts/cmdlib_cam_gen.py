# cmdlib + atan2 variants. a: plain patch  b: errno helper inside functions only  c: XY calls atan2f  d: XY calls atan2 overload  e: camera draft
import sys,subprocess
V=sys.argv[1]
def sub(p,*prs):
    s=open(p,newline='',encoding='latin-1').read(); n='\r\n' if '\r\n' in s else '\n'; s=s.replace('\r\n','\n')
    for a,b,c in prs:
        assert a in s,a[:40]; s=s.replace(a,b) if c==0 else s.replace(a,b,c)
    open(p,'w',newline='',encoding='latin-1').write(s.replace('\n',n))
if 'a' in V or 's' in V:
    p='workspace/src/libs/cmdlib/cmdlib.cpp'; s=open(p,newline='').read(); n='\r\n' if '\r\n' in s else '\n'; s=s.replace('\r\n','\n')
    s=s.replace("// defer errno.h: flags.tsv omits /MT, so <errno.h> errno pulls libc.lib(crt0dat.obj) vs libcmt.lib\n","// errno as <errno.h> declares it for /MT\nextern \"C\" int *__cdecl _errno(void);\n#undef errno\n#define errno (*_errno())\n")
    a=s.index('// DEFERRED (0x00408190'); b=s.index('FILE *SafeOpenWrite',a); s=s[:a]+s[b:]
    s=s.replace('\treturn f;\n}\n#endif\n','\treturn f;\n}\n',1)
    if 's' not in V:
        a=s.index('// DEFERRED (0x00408440)'); b=s.index('void SaveFile',a); s=s[:a]+s[b:]
        i=s.index('void SaveFile'); s=s[:i]+s[i:].replace('}\n#endif\n','}\n',1)
    open(p,'w',newline='').write(s.replace('\n',n))
X='workspace/src/radiant/XYWnd.cpp'
if 'c' in V or 'd' in V: sub(X,('float FUN_00407800(float y, float x);\n','',1),('FUN_00407800(point','atan2f(point' if 'c' in V else 'atan2(point',0))
M=[x for x in V if x in 'efgh']
if M: subprocess.run([sys.executable,'-I','workspace/drafts/mainfrm_41e540_gen.py',M[0]],check=True)
if 'n' in V: sub('workspace/src/libs/cmdlib/cmdlib.cpp',('\tf = SafeOpenWrite(filename);\n\tSafeWrite(f, buffer, count);','\tSafeWrite(f = SafeOpenWrite(filename), buffer, count);',1))
if 'o' in V: sub('workspace/src/libs/cmdlib/cmdlib.cpp',('#undef errno\n#define errno (*_errno())\n','',1),('strerror(errno)','strerror(*_errno())',0))
