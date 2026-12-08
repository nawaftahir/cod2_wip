import sys,re
v=sys.argv[1]
P='workspace/src/radiant/MainFrm.cpp'; s=open(P,newline='',encoding='latin-1').read(); n='\r\n' if '\r\n' in s[:500] else '\n'; s=s.replace(n,'\n')
i=s.index('// view of splines.h idCameraDef'); j=s.index('#line 290\n',i); s=s[:i]+s[j:]
s=s.replace('int __fastcall FUN_0041e540(int type, idCameraDef *cam);\n','')
for k,t in ((1,'INTERPOLATED'),(2,'SPLINE'),(0,'FIXED')): s=s.replace('FUN_0041e540(%d, DAT_00597154)'%k,'(int)DAT_00597154->startNewCamera(idCameraPosition::%s)'%t)
inc='#include "../universal/splines/q_shared.h"\n#include "../universal/splines/splines.h"\n'
if v=='a': s=s.replace('#include "../universal/assertive.h"\n',inc+'#include "../universal/assertive.h"\n',1)
if v in 'cdefgh': s=s.replace('#include "../universal/assertive.h"\n','#include "../universal/com_math.h"\nint Q_stricmp(const char *s1, const char *s2);\n// splines has its own vec4_t class and DotProduct macro\n#define vec4_t idVec4_t\n#define DotProduct(a, b) ((a)[0] * (b)[0] + (a)[1] * (b)[1] + (a)[2] * (b)[2])\n#include "../universal/splines/splines.h"\n#undef vec4_t\n#undef DotProduct\n#include "../universal/assertive.h"\n',1)
if v=='b': s=s.replace('#include "stdafx.h"\n','#include "stdafx.h"\n'+inc,1)
if v in 'ab': s=s.replace('#include "../universal/com_math.h"\n','void AngleVectors( const float angles[3], float forward[3], float right[3], float up[3] );'+'\n').replace('vec3_t dir, start, end, delta;','float dir[3], start[3], end[3], delta[3];')

if v in 'efgh': s=s.replace('int Q_stricmp(const char *s1, const char *s2);\n','int I_stricmp(const char *s0, const char *s1);\n#define Q_stricmp I_stricmp\n')
B=s[s.index('#include "../universal/com_math.h"\n'):s.index('#undef DotProduct\n')+len('#undef DotProduct\n')] if v not in 'ab' else ''
if v in 'fd': s=s.replace(B,'',1).replace('#include <stdio.h>\n','#include <stdio.h>\n'+B,1)
if v=='g': s=s.replace(B,'',1).replace('#include "stdafx.h"\n','#include "stdafx.h"\n'+B,1)
if v=='h': s=s.replace(B,'',1).replace('#line 290\n',B+'#line 290\n',1)
open(P,'w',newline='',encoding='latin-1').write(s.replace('\n',n))
