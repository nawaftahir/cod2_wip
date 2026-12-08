import sys
v=sys.argv[1]; R="workspace/src/"
def ed(f,*ps):
    s=open(R+f).read()
    for a,b in ps:
        assert a in s,(f,a[:60]); s=s.replace(a,b,1)
    open(R+f,"w").write(s)
if 1:
    ed("universal/splines/splines.h",("""/*
	void draw(bool editMode) {
                // gcc""","""
	void draw(bool editMode) {
                // gcc"""),("""		}
	}
*/
/*
	int numSegments()""","""		}
	}

/*
	int numSegments()"""))
d=open(R+"radiant/draw.cpp").read()
O="""            const float *a = g_qeglobals.d_points[g_qeglobals.d_edges[i].from];
            const float *b = g_qeglobals.d_points[g_qeglobals.d_edges[i].to];
            mid[0] = (b[0] + a[0]) * 0.5f;
            mid[1] = (b[1] + a[1]) * 0.5f;
            mid[2] = (b[2] + a[2]) * 0.5f;
"""
import re
et=re.search(r"(\w+) d_edges\[",d).group(1)
E="            const %s *edge = &g_qeglobals.d_edges[i];\n"%et
M="".join("            mid[%d] = (a[%d] + b[%d]) * 0.5f;\n"%(k,k,k) for k in range(3))
pf="g_qeglobals.d_points[edge->from]"; pt="g_qeglobals.d_points[edge->to]"
N={"a":E+"            const float *b = %s;\n            const float *a = %s;\n"%(pf,pt)+M,
"b":E+"            const float *b = NULL;\n            const float *a = %s;\n            b = %s;\n"%(pt,pf)+M}[v]
assert O in d; d=d.replace(O,N,1)
if 1:
    d=d.replace('#include "../universal/assertive.h"\n#include "refexport.h"\n','#include "../universal/splines/q_shared.h"\n#include "../universal/splines/splines.h"\n#include "../universal/assertive.h"\n#include "refexport.h"\n',1).replace("\n\n\n\n\n","\n\n\n",1)
    d=d.replace("void FUN_0040c620(void *wnd, bool enable);\n","\n")
    d=d.replace("extern void *DAT_00597154;\n","extern idCameraDef *DAT_00597154;\n")
    d=d.replace("FUN_0040c620(DAT_00597154, g_qeglobals.d_select_mode == 9 || g_qeglobals.d_select_mode == 8);","DAT_00597154->draw(static_cast<qboolean>(g_qeglobals.d_select_mode == 9 || g_qeglobals.d_select_mode == 8));")
i=d.index("void FUN_0040c210()\n{"); j=d.index("\n}\n",i); g=d[i:j]
C="    unsigned int color;\n"; assert C in g
g=g.replace(C,"",1).replace("    {\n        (*FUN_0059c468)","    {\n        unsigned int color;\n        (*FUN_0059c468)")
if 0: g=g.replace("    int vertCount;\n","",1).replace("        vertCount = 0;\n","        int vertCount = 0;\n")
g=g.replace("void FUN_0040c210()","static inline void Avg3(const float *a, const float *b, float *s) { s[0] = (a[0] + b[0]) * 0.5f; s[1] = (a[1] + b[1]) * 0.5f; s[2] = (a[2] + b[2]) * 0.5f; }\nvoid FUN_0040c210()",1)
d=d[:i]+g+d[j:]
open(R+"radiant/draw.cpp","w").write(d)

x=open(R+"radiant/XYWnd.cpp").read(); i=x.index("void CXYWnd::DrawClipPoints()"); A="    int nDim1 = (m_nViewType == YZ) ? 1 : 0;\n    int nDim2 = (m_nViewType == XY) ? 1 : 2;\n"; k=x.index(A,i)
B={"a":"    int nDim1 = (m_nViewType == YZ);\n    int nDim2 = (m_nViewType != XY) + 1;\n","b":"    int nDim2 = 0;\n    int nDim1 = (m_nViewType == YZ) ? 1 : 0;\n    nDim2 = (m_nViewType == XY) ? 1 : 2;\n"}[v]
open(R+"radiant/XYWnd.cpp","w").write(x[:k]+B+x[k+len(A):])
