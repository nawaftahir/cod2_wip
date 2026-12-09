# Run from the worktree root (or as a `par` generator): 0x40c210 + 0x40c620 exact. Edits the shared splines.h.
R = "workspace/src/"
def ed(f, *ps):
    s = open(R + f).read()
    for a, b in ps:
        assert a in s, (f, a[:60]); s = s.replace(a, b)
    open(R + f, "w").write(s)
ed("universal/splines/splines.h",
   ("/*\n\tvoid draw(bool editMode) {\n                // gcc", "\n\tvoid draw(bool editMode) {\n                // gcc"),
   ("\t\t}\n\t}\n*/\n/*\n\tint numSegments()", "\t\t}\n\t}\n\n/*\n\tint numSegments()"))
ed("radiant/draw.cpp",
   ('#include "../universal/assertive.h"\n#include "refexport.h"\n', '#include "../universal/splines/q_shared.h"\n#include "../universal/splines/splines.h"\n#include "../universal/assertive.h"\n#include "refexport.h"\n'),
   ("\n\n\n\n\n\n\n\n\n\n\n\n\n\nint FUN_0040be30", "\n\n\n\n\n\n\n\n\n\n\n\nint FUN_0040be30"),
   ("extern void *DAT_00597154;\nvoid FUN_0040c620(void *wnd, bool enable);\n", "extern idCameraDef *DAT_00597154;\n\n"),
   ("    unsigned int color;\n    int vertCount;\n\n    FUN_0040c100();", "    int vertCount;\n    int i;\n    unsigned int color;\n\n    FUN_0040c100();"),
   ("for (int i = 0; i < g_qeglobals.d_numpoints; i++)\n        {\n            vertCount = R_Add3DPoint(verts, g_qeglobals.d_points[i], &color, 4, vertCount", "for (i = 0; i < g_qeglobals.d_numpoints; i++)\n        {\n            vertCount = R_Add3DPoint(verts, g_qeglobals.d_points[i], &color, 4, vertCount"),
   ("for (int i = 0; i < g_qeglobals.d_numedges; i++)", "for (i = 0; i < g_qeglobals.d_numedges; i++)"),
   ("            const float *a = g_qeglobals.d_points[g_qeglobals.d_edges[i].from];\n            const float *b = g_qeglobals.d_points[g_qeglobals.d_edges[i].to];\n",
    "            const float *b = NULL;\n            const float *a = g_qeglobals.d_points[g_qeglobals.d_edges[i].to];\n            b = g_qeglobals.d_points[g_qeglobals.d_edges[i].from];\n"),
   *[("mid[%d] = (b[%d] + a[%d])" % (k, k, k), "mid[%d] = (a[%d] + b[%d])" % (k, k, k)) for k in range(3)],
   ("FUN_0040c620(DAT_00597154, g_qeglobals.d_select_mode == 9 || g_qeglobals.d_select_mode == 8);", "DAT_00597154->draw(static_cast<qboolean>(g_qeglobals.d_select_mode == 9 || g_qeglobals.d_select_mode == 8));"))
