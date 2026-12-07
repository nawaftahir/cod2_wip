import sys,re
R=sys.argv[1]; which=sys.argv[2:]
def ld(f): return open(R+'/src/'+f,encoding='latin1',newline='').read()
def sv(f,s): open(R+'/src/'+f,'w',encoding='latin1',newline='').write(s)
def pick(s,d):
    o=[];k=[]
    for l in s.splitlines(1):
        t=l.strip()
        if t in('#ifdef GFX_DLL','#ifndef GFX_DLL'): k.append([1,(t[3]=='d')==d]); continue
        if re.match(r'#\s*if',t): k.append([0,True])
        elif t.startswith('#else') and k and k[-1][0]: k[-1][1]^=True; continue
        elif re.match(r'#\s*endif',t) and k:
            if k.pop()[0]: continue
        if all(x[1] for x in k): o.append(l)
    return ''.join(o)
if 'filter' in which:
    f='universal/com_shared.cpp'; s=ld(f); i=s.index('bool Com_Filter('); j=s.index('bool Com_FilterPath('); b=s[i:j]
    g=pick(b,True).rstrip()+'\n'; c=pick(b,False).rstrip()+'\n'
    g=g.replace("\t\t\tchar ch;\n\twhile((ch = *f) != 0)\n","\t\t\tchar ch;\n\t\t\twhile((ch = *f) != 0)\n").replace('\tconst char *f = filter;\n\n\tchar ch;\n\twhile','\tconst char *f = filter;\n\tchar ch;\n\n\twhile')
    g=g.replace('return qtrue','return true').replace('return qfalse','return false')
    sv(f,s[:i]+'// same function, but retail compiled it from slightly different code in each binary\n#ifdef GFX_DLL\n'+g+'#else\n'+c+'#endif\n\n'+s[j:])
if 'swap' in which:
    f='universal/q_shared.cpp'; s=ld(f)
    for a,b in (('s_LittleLong64','_LittleLong64'),('s_LittleFloatAsInt','_LittleFloatWrite'),('s_LittleFloat','_LittleFloatRead'),('value1','infoValue')): s=re.sub(r'\b%s\b'%a,b,s)
    s=s.replace('( float (*)( int ) )Float','Float').replace('float FloatReadSwap( float f );','float FloatReadSwap( int n );').replace('float FloatReadNoSwap( float f );','float FloatReadNoSwap( int n );')
    i=s.index('int64_t LittleLong64( int64_t l )\n{'); j=s.index('void Swap_Init()\n{'); b=pick(s[i:j],True)
    b=b.replace('}\nint FloatWriteSwap','}\n\nint FloatWriteSwap')
    s=s[:i]+b+s[j:]
    s=s.replace('#ifdef GFX_DLL\n\tdst = infoValue[valueindex];\n#else\n\tdst = infoValue[valueindex];\n#endif\n','\tdst = infoValue[valueindex];\n')
    sv(f,s)
