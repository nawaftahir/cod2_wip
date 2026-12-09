import sys
V=sys.argv[1]; P='workspace/src/radiant/Pmesh.cpp'
s=open(P,newline='',encoding='latin-1').read(); n='\r\n' if '\r\n' in s else '\n'; s=s.replace('\r\n','\n')
i=s.index('int FUN_00434360(const float *planes, bool bRemove)\n{'); j=s.index('\n}\n',i)+3; t=s[i:j]
def r(a,b,c=1):
    global t
    assert a in t,a; t=t.replace(a,b) if c==0 else t.replace(a,b,c)
if 's' in V: r('DAT_010a44b4','selected_brushes',0)
if 'S' in V:
    a=s.index('void FUN_0042a040(patchMesh_t *p, PatchControl *c)\n{'); b=s.index('\n}\n',a); s=s[:a]+s[a:b].replace('DAT_010a44b4','selected_brushes')+s[b:]
    i=s.index('int FUN_00434360(const float *planes, bool bRemove)\n{'); j=s.index('\n}\n',i)+3
if 'h' in V: r('                    bChanged = true;\n                    FUN_0042a040(p, c);\n','                    FUN_0042a040(p, c);\n                    bChanged = true;\n')
if 'r' in V: r('                        int n = g_qeglobals.d_num_move_points - idx;\n                        if (n - 1 > 0)\n','                        if (g_qeglobals.d_num_move_points - idx - 1 > 0)\n'); r('(n - 1) * 4','(g_qeglobals.d_num_move_points - idx - 1) * 4')
if 'q' in V: r('                        int n = g_qeglobals.d_num_move_points - idx;\n                        if (n - 1 > 0)\n','                        if (g_qeglobals.d_num_move_points - (idx + 1) > 0)\n'); r('(n - 1) * 4','(g_qeglobals.d_num_move_points - (idx + 1)) * 4')
if 'x' in V: r('DotProduct(p->ctrl[x][y].xyz, pl[k].n)','DotProduct(c->xyz, pl[k].n)')
if 'y' in V: r('IndexOfMovePoint(&p->ctrl[x][y])','IndexOfMovePoint(c)',0)
if 'f' in V: r('IndexOfMovePoint(&p->ctrl[x][y])','FUN_00429df0(&p->ctrl[x][y])',0)
if 'g' in V: r('FUN_0042a040(p, c)','FUN_0042a040(p, &p->ctrl[x][y])'); r('                PatchControl *c = &p->ctrl[x][y];\n',''); 
if 'e' in V: r('IndexOfMovePoint(&p->ctrl[x][y]) < 0','IndexOfMovePoint(&p->ctrl[x][y]) == -1')
if 'a' in V: r('    bool bChanged = false;\n','    int bChanged = false;\n')
if 'b' in V: r('                int k;\n                for (k = 0; k < 4; k++)\n                    if (DotProduct(p->ctrl[x][y].xyz, pl[k].n) >= pl[k].d)\n                        break;\n                if (k != 4)\n                    continue;\n','                if (!InHitPlanes(p->ctrl[x][y].xyz, pl))\n                    continue;\n')
if 'c' in V: r('                        g_qeglobals.d_num_move_points--;','                        g_qeglobals.d_num_move_points -= 1;')
if 'd' in V: r('                    int idx = IndexOfMovePoint(&p->ctrl[x][y]);\n','                    int idx = IndexOfMovePoint(c);\n')
if 'k' in V: r('IndexOfMovePoint(&p->ctrl[x][y]) < 0','IndexOfMovePoint(c) < 0')
s=s[:i]+t+s[j:]; open(P,'w',newline='',encoding='latin-1').write(s.replace('\n',n))
