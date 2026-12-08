#include "stdafx.h"
#include <stddef.h>
#include <string.h>
#include "radiant_wnd.h"
#include "../universal/com_math.h"
#include <afxtempl.h>
#include "../universal/assertive.h"
#include "PrefsDlg.h"

// level-1 assert
#define assert1(expr)  { static bool s_assertDisable; if (!(expr) && !s_assertDisable) { switch (FUN_0047d980(#expr, __FILE__, __LINE__, 1, 1)) { case 0: DebugBreak(); break; case 2: s_assertDisable = true; break; } } }
#include "../universal/splines/util_list.h"
#include "refexport.h"

// Cam_Draw context (layouts from retail accesses)
struct GfxPointVertex { float xyz[3]; unsigned char color[4]; };
int R_Add3DLine(GfxPointVertex *verts, const float *p1, const float *p2, const void *color, int width, int vertCount, int maxVertCount);

struct epair_t;
struct eclass_t
{
    unsigned char pad00[4];
    char *name;
    int fixedsize;
    float mins[3];
    unsigned char pad18[0xc];
    float color[3];
    unsigned char pad30[0x160 - 0x30];
    unsigned char flags;
};
struct entity_t
{
    unsigned char pad00[0x50];
    eclass_t *eclass;
    unsigned char pad54[4];
    float origin[3];
    epair_t *epairs;
};
struct entityInst_t { unsigned char pad00[8]; entity_t *def; };
struct radMat_t { unsigned char pad00[0x1c]; int flags; };
struct texdef_t { radMat_t *radMat; float scale[2]; float shift[2]; float rotate; float crossterm; };
struct face_t { unsigned char pad00[0x24]; texdef_t texdef[2]; unsigned char pad5c[0x44]; int field_a0; unsigned char pada4[4]; };
struct brushdef_t
{
    unsigned char pad00[8];
    entity_t *owner;
    unsigned char pad0c[0x14];
    float mins[3];
    float maxs[3];
    unsigned char pad38[4];
    face_t *faces;
};
struct faceRender_t { void *matHandle; int vertCount; void *vertHandle; };
struct brush_t
{
    brush_t *prev;
    brush_t *next;
    entityInst_t *owner;
    unsigned char pad0c[8];
    brushdef_t *def;
    int faceCount;
    faceRender_t *faces;
    unsigned char pad20[6];
    unsigned char hiddenBrush;
};
struct SelFace { brush_t *brush; faceRender_t *face; int index; };
float FUN_00401b80();
float FUN_00401bd0();

char *ValueForKey(epair_t *&e, const char *key);
bool FUN_00465d80(entity_t *e, const char *key);
bool FUN_0044f5d0(brush_t *b);
void FUN_0045d7f0(brush_t *b, int a, int c, int d, int e, int f, const unsigned int *color, int g, bool h);
int FUN_0045d9a0(face_t *face, int a, const unsigned int *color, int width, int count, int max, GfxPointVertex *verts);
void FUN_0045def0(int *vertCount, face_t *face, const unsigned int *color, int *indexCount, int maxIndices, unsigned short *indices,
                  int maxVerts, float (*xyzw)[4], float (*normal)[3], unsigned int *colors, float (*st)[2]);
void FUN_0040bff0();
void FUN_0040c210();
void FUN_0040c4a0(float (*quad)[4]);
bool FUN_0042af90(const float *origin, unsigned char *hitInfo, const float *dir, float *hit);
void FUN_0042e290(const float *center);
void FUN_0045f7e0();
void FUN_00451c00(brush_t *b, unsigned int *outColor);
void __stdcall FUN_00405bb0(const float *origin, float radius, float top, float bottom, const GfxColor *color, int segments);

struct CAdvCurveEditDlg { int FUN_00401d90(); bool FUN_00401d30(); };
// view of splines.h idPointListInterface (splines.h does not build next to com_math.h)
class idPointListInterface
{
public:
    virtual ~idPointListInterface() {}
    virtual int numPoints() { return 0; }
    virtual void addPoint(const float x, const float y, const float z) {}
    virtual void addPoint(const float *v) {}
    virtual void removePoint(int index) {}
    virtual float *getPoint(int index) { return NULL; }
    void drawSelection();
    idList<int> selectedPoints;
};

extern brush_t active_brushes;
extern brush_t selected_brushes;
extern brush_t *dword_01233464;
extern bool DAT_0109fe5e;
extern int dword_01129934;
extern int dword_01129938;
extern float color_011297b8[4];
extern float color_01129808[4];
extern void *dword_011298c8;
extern void *DAT_011298d0;
extern idPointListInterface *dword_011298b4;
extern int DAT_011298b0;
extern void *dword_011298ec;
extern int dword_011298dc;
extern int dword_011298e0;
extern int dword_011298e4;
extern int dword_011298e8;
extern HWND dword_01233fb4;
extern HWND dword_01233b84;
extern CAdvCurveEditDlg DAT_01233b68;
extern CArray<SelFace, const SelFace &> g_SelectedFaces;
extern int DAT_01128d90;
extern CPrefsDlg *dword_01233b64;
extern bool byte_0123353c;
extern bool byte_01233558;
extern bool byte_0109fe5c;
extern brush_t DAT_0109fe08;
extern brush_t DAT_0109fe30;
extern int dword_01233514;
extern int dword_01147dd0;
extern int dword_01147dd4;
extern float color_01129748[4];


class CXYWnd;
class CMainFrame
{
public:
    void OnKeyDown(UINT nChar, UINT nRepCnt, UINT nFlags);
    BOOL OnMouseWheel(UINT nFlags, short zDelta, CPoint pt);
};
void __stdcall FUN_004137d0(CMainFrame *self, UINT nChar);
struct orientation_t { float origin[3]; float axis[3][3]; };
extern orientation_t g_editorOrientation;
void OrientationPosToLocal(const orientation_t *orient, const float *pos, float *out);
void OrientationDirToLocal(const orientation_t *orient, const float *dir, float *out);
extern CMainFrame *g_pParentWnd;
extern HWND dword_010bcd58;



























class CCamWnd;
void __stdcall FUN_00405380(CCamWnd *camera);
faceRender_t *FUN_00458fa0(const float *origin, const float *dir, brush_t *b, float *dist, float *outNormal);

struct plane_t
{
    float normal[3];
    double dist;
    int type;
};

struct CMainFrameCamView
{
    unsigned char pad[0x78c];
    CCamWnd *m_pCamWnd;
    unsigned char pad790[0x50];
    struct { unsigned char pad[0xf4]; int field_f4; } *field_7e0;
};


IMPLEMENT_DYNCREATE(CCamWnd, CWnd)

CCamWnd::CCamWnd()
{
    m_pXYFriend = NULL;
    memset(&m_Camera, 0, sizeof(m_Camera));
    m_bClipMode = false;
    field_120 = 0;
    field_124 = 0;
    field_128 = true;
    Cam_Init();
}

CCamWnd::~CCamWnd()
{
}

BEGIN_MESSAGE_MAP(CCamWnd, CWnd)
    ON_WM_KEYDOWN()
    ON_WM_PAINT()
    ON_WM_DESTROY()
    ON_WM_CLOSE()
    ON_WM_MOUSEMOVE()
    ON_WM_LBUTTONDOWN()
    ON_WM_LBUTTONUP()
    ON_WM_MBUTTONDOWN()
    ON_WM_MBUTTONUP()
    ON_WM_RBUTTONDOWN()
    ON_WM_RBUTTONUP()
    ON_WM_CREATE()
    ON_WM_SIZE()
    ON_WM_NCCALCSIZE()
    ON_WM_KILLFOCUS()
    ON_WM_SETFOCUS()
    ON_WM_KEYUP()
    ON_WM_MOUSEWHEEL()
    ON_WM_SYSKEYDOWN()
END_MESSAGE_MAP()

LRESULT CALLBACK CamWndProc(HWND window, UINT message, WPARAM wparam, LPARAM lparam)
{
    RECT rect;
    GetClientRect(window, &rect);
    switch (message)
    {
    case WM_KILLFOCUS:
    case WM_SETFOCUS:
        SendMessageA(window, WM_NCACTIVATE, message == WM_SETFOCUS, 0);
        return 0;
    case WM_NCCALCSIZE:
        DefWindowProcA(window, message, wparam, lparam);
        return WVR_REDRAW;
    }
    return DefWindowProcA(window, message, wparam, lparam);
}

void FUN_0047a760(const char *format, ...);

BOOL CCamWnd::PreCreateWindow(CREATESTRUCT &create)
{
    WNDCLASSA windowClass;
    HINSTANCE instance = AfxGetInstanceHandle();
    if (!::GetClassInfoA(instance, "QCamera", &windowClass))
    {
        memset(&windowClass, 0, sizeof(windowClass));
        windowClass.style = CS_NOCLOSE;
        windowClass.lpszClassName = "QCamera";
        windowClass.hCursor = LoadCursorA(NULL, IDC_ARROW);
        windowClass.lpfnWndProc = CamWndProc;
        if (!AfxRegisterClass(&windowClass))
            FUN_0047a760("CCamWnd RegisterClass: failed");
    }
    create.lpszClass = "QCamera";
    create.lpszName = "CAM";
    if (create.style != 0x56c70000)
        create.style = 0x56000000;
    return CWnd::PreCreateWindow(create);
}

void CCamWnd::OnKeyDown(UINT key, UINT repeat, UINT flags)
{
    g_pParentWnd->OnKeyDown(key, repeat, flags);
}

void __stdcall FUN_00406610(CCamWnd *camera);

void CCamWnd::OnPaint()
{
    PAINTSTRUCT ps;
    if (re.BeginWindow && re.BeginWindow(dword_010bcd58))
    {
        BeginPaint(&ps);
        dword_01233464 = NULL;
        if (DAT_0109fe5e && byte_0123353c && byte_01233558)
        {
            int state;
            if (reinterpret_cast<CMainFrameCamView *>(g_pParentWnd)->field_7e0->field_f4 == 1)
                state = !byte_0109fe5c;
            else
                state = byte_0109fe5c;
            dword_01233464 = &DAT_0109fe08;
            if (!state)
                dword_01233464 = &DAT_0109fe30;
        }
        re.BeginScene();
        re.ClearScreen(7, color_01129748, 1.0f, 0);
        FUN_00406610(this);
        re.EndScene();
        re.EndWindow(dword_010bcd58);
        if (dword_01233514)
            dword_01147dd4 = dword_01147dd0;
        EndPaint(&ps);
    }
}

void CCamWnd::SetXYFriend(CXYWnd *window)
{
    m_pXYFriend = window;
}

void CCamWnd::OnClose()
{
    Default();
}

// Retail 0x004032a0: camera mouse movement and last-cursor tracking.
void CCamWnd::OnMouseMove(UINT flags, CPoint point)
{
    CRect rect;
    GetClientRect(rect);
    Cam_MouseMoved(point.x, rect.bottom - 1 - point.y, flags);
    m_ptLastCursor = point;
}



void CCamWnd::OnLButtonDown(UINT flags, CPoint point)
{
    m_ptLastCursor = point;
    OriginalMouseDown(flags, point);
}



void CCamWnd::OnLButtonUp(UINT flags, CPoint point)
{
    OriginalMouseUp(flags, point);
}

void CCamWnd::OnMButtonDown(UINT flags, CPoint point)
{
    OriginalMouseDown(flags, point);
}



void CCamWnd::OnMButtonUp(UINT flags, CPoint point)
{
    OriginalMouseUp(flags, point);
}

void CCamWnd::OnRButtonDown(UINT flags, CPoint point)
{
    OriginalMouseDown(flags, point);
}

void CCamWnd::OnRButtonUp(UINT flags, CPoint point)
{
    OriginalMouseUp(flags, point);
}

int CCamWnd::OnCreate(LPCREATESTRUCT create)
{
    if (Default() == -1)
        return -1;
    dword_010bcd58 = GetSafeHwnd();
    return 0;
}





// Retail 0x004034f0: shared release behavior behind three mouse-up handlers.
void CCamWnd::OriginalMouseUp(UINT flags, CPoint point)
{
    CRect rect;
    GetClientRect(rect);
    Cam_MouseUp(point.x, rect.bottom - 1 - point.y, flags);
    if (!(flags & (MK_LBUTTON | MK_RBUTTON | MK_MBUTTON)))
        ReleaseCapture();
}

void CCamWnd::OriginalMouseDown(UINT flags, CPoint point)
{
    CRect rect;
    GetClientRect(rect);
    SetFocus();
    SetCapture();
    Cam_MouseDown(point.x, rect.bottom - 1 - point.y, flags);
}

void CCamWnd::Cam_Init()
{
    m_Camera.timing = 0;
    m_Camera.origin[0] = 0;
    m_Camera.origin[1] = 20;
    m_Camera.origin[2] = 46;
    m_Camera.color[0] = 0.3f;
    m_Camera.color[1] = 0.3f;
    m_Camera.color[2] = 0.3f;
}

void __stdcall FUN_004035a0(CCamWnd *camera)
{
    vec3_t angles;
    VectorCopy(camera->m_Camera.angles, angles);
    angles[0] = -angles[0];
    AngleVectors(angles, camera->m_Camera.vpn, camera->m_Camera.vright, camera->m_Camera.vup);
    YawVectors(camera->m_Camera.angles[1], camera->m_Camera.forward, camera->m_Camera.right);
}

class CPrefsDlg;
#include "PrefsDlg.h"
#include <math.h>
extern CPrefsDlg *dword_01233b64;
extern unsigned dword_0123348c;
extern int dword_0058fbe0;

void __stdcall FUN_00403610(CCamWnd *cam, int up)
{
    float start[3], dir[3], d, current, bestd;
    brush_t *b;

    start[0] = cam->m_Camera.origin[0];
    start[1] = cam->m_Camera.origin[1];
    start[2] = 131072.0f;
    dir[1] = 0;
    dir[0] = 0;
    dir[2] = -1;
    current = 131072.0f - (cam->m_Camera.origin[2] - 48.0f);
    bestd = 0;
    if (up == 0)
        bestd = 262144.0f;
    for (b = active_brushes.next; b != &active_brushes; b = b->next)
    {
        if (!FUN_00458fa0(start, dir, b, &d, 0))
            continue;
        if (up)
        {
            if (d < current && d > bestd)
                bestd = d;
        }
        else if (d > current && d < bestd)
            bestd = d;
    }
    if (bestd == 0 || bestd == 262144.0f)
        return;
    dword_0123348c |= 0x21;
    cam->m_Camera.origin[2] += current - bestd;
}

// FUN_00403720..FUN_004039e0: mouse-drag camera modes, all follow the cursor delta then recentre it
void Sys_GetCursorPos(int *x, int *y);

void FUN_00403720(CCamWnd *cam)
{
    int x, y;
    float step;

    Sys_GetCursorPos(&x, &y);
    if (x != cam->m_ptCursor.x || y != cam->m_ptCursor.y)
    {
        vec3_t forward;

        x -= cam->m_ptCursor.x;
        step = x * (dword_01233b64->m_nMoveSpeed / 500.0f);
        cam->m_Camera.angles[1] -= step;
        y -= cam->m_ptCursor.y;
        step = y * (dword_01233b64->m_nMoveSpeed / -250.0f);
        forward[0] = cam->m_Camera.vpn[0];
        forward[1] = cam->m_Camera.vpn[1];
        forward[2] = 0;
        Vec3Normalize(forward);
        VectorMA(cam->m_Camera.origin, step, forward, cam->m_Camera.origin);
        SetCursorPos(cam->m_ptCursor.x, cam->m_ptCursor.y);
        cam->field_128 = false;
        ShowCursor(FALSE);
        dword_0123348c |= dword_01233b64->m_bCamXYUpdate ? 5 : 1;
    }
}

void FUN_00403840(CCamWnd *cam)
{
    int x, y;
    float step;

    Sys_GetCursorPos(&x, &y);
    if (x != cam->m_ptCursor.x || y != cam->m_ptCursor.y)
    {
        x -= cam->m_ptCursor.x;
        step = x * (dword_01233b64->m_nMoveSpeed / 500.0f);
        cam->m_Camera.angles[1] -= step;
        y -= cam->m_ptCursor.y;
        step = y * (dword_01233b64->m_nMoveSpeed / 500.0f);
        cam->m_Camera.angles[0] -= step;
        SetCursorPos(cam->m_ptCursor.x, cam->m_ptCursor.y);
        cam->field_128 = false;
        ShowCursor(FALSE);
        dword_0123348c |= dword_01233b64->m_bCamXYUpdate ? 5 : 1;
    }
}

void FUN_00403920(CCamWnd *cam)
{
    int x, y;
    float step;

    Sys_GetCursorPos(&x, &y);
    if (x != cam->m_ptCursor.x || y != cam->m_ptCursor.y)
    {
        x -= cam->m_ptCursor.x;
        step = x * 0.35f;
        cam->m_Camera.angles[1] -= step;
        y -= cam->m_ptCursor.y;
        step = y * 0.35f;
        cam->m_Camera.angles[0] -= step;
        SetCursorPos(cam->m_ptCursor.x, cam->m_ptCursor.y);
        cam->field_128 = false;
        ShowCursor(FALSE);
        dword_0123348c |= dword_01233b64->m_bCamXYUpdate ? 5 : 1;
    }
}

void FUN_004039e0(CCamWnd *cam)
{
    int x, y;
    float step;

    Sys_GetCursorPos(&x, &y);
    if (x != cam->m_ptCursor.x || y != cam->m_ptCursor.y)
    {
        x -= cam->m_ptCursor.x;
        step = x * (dword_01233b64->m_nMoveSpeed / 300.0f);
        VectorMA(cam->m_Camera.origin, step, cam->m_Camera.vright, cam->m_Camera.origin);
        y -= cam->m_ptCursor.y;
        step = y * (dword_01233b64->m_nMoveSpeed / 300.0f);
        cam->m_Camera.origin[2] -= step;
        SetCursorPos(cam->m_ptCursor.x, cam->m_ptCursor.y);
        cam->field_128 = false;
        ShowCursor(FALSE);
        dword_0123348c |= dword_01233b64->m_bCamXYUpdate ? 5 : 1;
    }
}

void CCamWnd::Cam_MouseControl(float dtime)
{
    float xf, yf;

    if (dword_01233b64->m_nMouseButtons == 2)
    {
        if (m_nCambuttonstate != (MK_RBUTTON | MK_SHIFT))
            return;
    }
    else
    {
        if (m_nCambuttonstate != MK_RBUTTON)
            return;
        bool bAlt = ((unsigned)GetKeyState(VK_MENU) >> 15) & 1;
        if (bAlt)
            return;
    }

    int nUpdate = dword_01233b64->m_bCamXYUpdate ? 5 : 1;
    if (dword_01233b64->m_bCameraMode)
        return;

    xf = (float)(m_ptButton.x - m_Camera.width / 2) / (m_Camera.width / 2);
    yf = (float)(m_ptButton.y - m_Camera.height / 2) / (m_Camera.height / 2);

    xf *= 1.0 - fabs(yf);
    if (xf < 0)
    {
        xf += 0.1;
        if (xf > 0)
            xf = 0;
        else if (xf < -0.33f)
            xf = -0.33f;
    }
    else
    {
        xf -= 0.1;
        if (xf < 0)
            xf = 0;
        else if (xf > 0.33f)
            xf = 0.33f;
    }

    dword_0123348c |= nUpdate;
    float scale = (float)(dword_01233b64->m_nMoveSpeed * 6.0f) * yf * dtime;
    m_Camera.origin[0] += scale * m_Camera.forward[0];
    m_Camera.origin[1] += scale * m_Camera.forward[1];
    m_Camera.origin[2] += scale * m_Camera.forward[2];
    m_Camera.angles[1] -= (float)(dword_0058fbe0 * 10.0f) * xf * dtime;
    ::PostMessage(((CWnd *)g_pParentWnd)->m_hWnd, WM_TIMER, 0, 0);
}

void CCamWnd::FUN_00403ce0(int x, int y, float *dir)
{
    float scale;
    if (m_Camera.height > m_Camera.width)
        scale = 2.0f / m_Camera.height;
    else
        scale = 2.0f / m_Camera.width;
    int dy = y - m_Camera.height / 2;
    int dx = x - m_Camera.width / 2;
    float u = dy * scale;
    float r = dx * scale;
    dir[0] = r * m_Camera.vright[0] + u * m_Camera.vup[0] + m_Camera.vpn[0];
    dir[1] = r * m_Camera.vright[1] + u * m_Camera.vup[1] + m_Camera.vpn[1];
    dir[2] = r * m_Camera.vright[2] + u * m_Camera.vup[2] + m_Camera.vpn[2];
    Vec3Normalize(dir);
}


void FUN_00403dc0(int x1, int y1, int x2, int y2, plane_t *planes)
{
    int xmin = x1 < x2 ? x1 : x2;
    int xmax = x1 - xmin + x2;
    int ymin = y1 < y2 ? y1 : y2;
    int ymax = y1 - ymin + y2;

    CCamWnd *cam = reinterpret_cast<CMainFrameCamView *>(g_pParentWnd)->m_pCamWnd;
    float origin[3];
    float pts[4][3];
    cam->FUN_00403ce0(xmin, ymin, pts[0]);
    cam->FUN_00403ce0(xmin, ymax, pts[1]);
    cam->FUN_00403ce0(xmax, ymax, pts[2]);
    cam->FUN_00403ce0(xmax, ymin, pts[3]);

    VectorCopy(cam->m_Camera.origin, origin);

    for (int i = 0; i < 4; i++)
    {
        Vec3Cross(pts[i], pts[(i + 3) % 4], planes[i].normal);
        planes[i].dist = DotProduct(planes[i].normal, origin);
        planes[i].type = -1;
    }
}

struct trace_t { brush_t *brush; void *face; float dist; bool selected; float normal[3]; };
struct selbrush_t;
extern selbrush_t selected_selbrushes;
extern double DAT_01129940;
extern bool DAT_0109fe5f;
extern int DAT_010bcd2c;
extern bool DAT_0112993c;
extern bool DAT_0112993d;
void SinCosDegrees(float angle, float *s, float *c);
void AxisClear(float (*axis)[3]);
void FUN_0046e4a0();
trace_t FUN_0046ef10(const float *origin, const float *dir, int flags);
void FUN_00470c50(float *mid);
void FUN_00470a50(float mins[3], float maxs[3]);
void FUN_00470ef0(int axis, float deg, bool bUpdate, bool bMouse);
void FUN_0042f950(int value);
void FUN_0046fd50(float *delta, bool bSnap);
void FUN_0046fe50();
void FUN_004433b0();
void Undo_GeneralStart(char *operation);
void Undo_AddBrushList(selbrush_t *list);
void FUN_00443f80(selbrush_t *list);
void Undo_End();
void FUN_0046fbe0(bool bDeselectFaces);
void FUN_0046f0b0(brush_t *brush, bool bComplete, bool bStatus, bool bPositionView);
void FUN_0046ddc0();
void FUN_00465bf0(entity_t *e, const char *key, const char *value);
void FUN_00467d00(entity_t *e, const float *normal);
void Drag_Begin(int x, int y, int buttons, const float *xaxis, const float *yaxis, const float *origin, const float *dir,
                void (*pfnDragRect)(int, int, int, int, float *));
void Sys_Printf(const char *text, ...);
void Sys_GetCursorPos(int *x, int *y);
void Drag_MouseMoved(int x, int y, int buttons, float *origin, float *dir);
void FUN_004733f0(int);
void FUN_00472860(float x, float y);
int FUN_00449760();

static __forceinline bool AltDown()
{
    return (unsigned)GetAsyncKeyState(VK_MENU) >> 15 & 1;
}

struct qeglobals_t { unsigned char pad_00[0x14]; int d_gridsize; };
extern qeglobals_t g_qeglobals;

// Alt + middle click moves the selection to the clicked point, adding Shift copies it first
void CCamWnd::Cam_MouseDown(int x, int y, int buttons)
{
    brush_t *b;

    dword_01233b64->LoadPrefs();
    GetCursorPos(&m_ptCursor);
    m_nCambuttonstate = buttons;
    m_ptButton.x = x;
    m_ptButton.y = y;
    int nMouseButton = dword_01233b64->m_nMouseButtons == 2 ? MK_RBUTTON : MK_MBUTTON;

    if (buttons == (nMouseButton | MK_CONTROL) && AltDown() && DAT_011298b0 != 4)
    {
        vec3_t dir;
        if (selected_brushes.next == &selected_brushes)
            return;
        FUN_0046e4a0();
        FUN_00403ce0(x, y, dir);
        trace_t trace = FUN_0046ef10(m_Camera.origin, dir, 0x200);
        if (!trace.brush)
            return;

        CString str;
        vec3_t mid, mins, maxs;
        FUN_00470c50(mid);
        FUN_00470a50(mins, maxs);
        mid[2] = mins[2];
        bool hasBrush = false;
        for (b = selected_brushes.next; b != &selected_brushes; b = b->next)
        {
#line 653
            assert(b->owner->def == b->def->owner);
            if (!b->owner->def->eclass->fixedsize)
            {
                if (dword_01233b64->m_bDropModel || dword_01233b64->m_bOrientModel)
                {
                    Sys_Printf("can only alt + shift + middle click if an entity is selected\n");
                    return;
                }
                hasBrush = true;
            }
        }
        if (dword_01233b64->m_bDropModel || dword_01233b64->m_bOrientModel)
        {
            if (selected_brushes.next->next != &selected_brushes)
            {
                Sys_Printf("can only ctrl + alt + left click with DROP MODEL if a single brush is selected\n");
                return;
            }
            for (b = selected_brushes.next; b != &selected_brushes; b = b->next)
            {
                if (dword_01233b64->m_bDropModel)
                {
                    FUN_00465bf0(b->owner->def, "angles", "0 0 0");
                    FUN_00470ef0(0, rand() / 32768.0f * 5.0f - 2.5f, true, false);
                    FUN_00470ef0(1, rand() / 32768.0f * 5.0f - 2.5f, true, false);
                    FUN_00470ef0(2, rand() / 32768.0f * 360.0f, true, false);
                    dword_01233b64->LoadPrefs();
                    float base = dword_01233b64->m_nScaleBase / 100.0f;
                    float range = dword_01233b64->m_nScaleRange / 100.0f;
                    str.Format("%f", rand() / 32768.0f * (range + range) + base - range);
                    FUN_00465bf0(b->owner->def, "modelscale", str);
                }
                if (dword_01233b64->m_bOrientModel)
                    FUN_00467d00(b->owner->def, trace.normal);
                VectorCopy(b->owner->def->origin, mid);
            }
        }
        vec3_t end, delta;
        VectorMA(m_Camera.origin, trace.dist, dir, end);
        if (!dword_01233b64->field_2a8)
            end[2] += dword_01233b64->m_nDropHeight;
        if (hasBrush && !dword_01233b64->m_bNoClamp)
        {
            for (int i = 0; i < 3; i++)
                end[i] = floor(end[i] / g_qeglobals.d_gridsize + 0.5) * g_qeglobals.d_gridsize;
        }
        if (reinterpret_cast<CMainFrameCamView *>(g_pParentWnd)->field_7e0)
            ((CXYWnd *)reinterpret_cast<CMainFrameCamView *>(g_pParentWnd)->field_7e0)->SetRotateMode(false);
        VectorSubtract(end, mid, delta);
        FUN_0046fd50(delta, 0);
        dword_0123348c = -1;
        return;
    }

    if (AltDown() && (buttons == (MK_LBUTTON | MK_CONTROL) || buttons == (nMouseButton | MK_SHIFT)) && DAT_011298b0 != 4)
    {
        vec3_t dir;
        if (selected_brushes.next == &selected_brushes)
            return;
        FUN_0046e4a0();
        FUN_00403ce0(x, y, dir);
        trace_t trace = FUN_0046ef10(m_Camera.origin, dir, 0x200);
        if (!trace.brush)
            return;

        brush_t *original = NULL;
        if (buttons & MK_SHIFT)
        {
            if (selected_brushes.next->next != &selected_brushes)
            {
                Sys_Printf("can only alt + shift + middle click if a single brush is selected\n");
                return;
            }
            original = selected_brushes.next;
        }
        if (dword_01233b64->m_bDropModel || dword_01233b64->m_bOrientModel)
        {
            if (selected_brushes.next->next != &selected_brushes)
            {
                Sys_Printf("can only ctrl + alt + left click with DROP MODEL if a single brush is selected\n");
                return;
            }
            for (b = selected_brushes.next; b != &selected_brushes; b = b->next)
            {
                if (!b->owner->def->eclass->fixedsize)
                {
                    Sys_Printf("can only alt + shift + middle click if an entity is selected\n");
                    return;
                }
            }
        }
        vec3_t mid, mins, maxs;
        FUN_00470c50(mid);
        FUN_00470a50(mins, maxs);
        mid[2] = mins[2];
        int gridsize = g_qeglobals.d_gridsize;
        g_qeglobals.d_gridsize = 0;
        FUN_0046fe50();
        g_qeglobals.d_gridsize = gridsize;
        FUN_004433b0();
        Undo_GeneralStart("duplicate");
        Undo_AddBrushList(&selected_selbrushes);
        if (dword_01233b64->m_bDropModel || dword_01233b64->m_bOrientModel)
        {
            for (b = selected_brushes.next; b != &selected_brushes; b = b->next)
            {
                if (dword_01233b64->m_bDropModel)
                {
                    CString str;
                    str.Format("0 0 0");
                    FUN_00465bf0(b->owner->def, "angles", str.GetBuffer(0));
                    FUN_00470ef0(0, rand() / 32768.0f * 5.0f - 2.5f, true, false);
                    FUN_00470ef0(1, rand() / 32768.0f * 5.0f - 2.5f, true, false);
                    FUN_00470ef0(2, rand() / 32768.0f * 360.0f, true, false);
                    float base = dword_01233b64->m_nScaleBase / 100.0f;
                    float range = dword_01233b64->m_nScaleRange / 100.0f;
                    str.Format("%f", rand() / 32768.0f * (range + range) + base - range);
                    FUN_00465bf0(b->owner->def, "modelscale", str.GetBuffer(0));
                }
                if (dword_01233b64->m_bOrientModel)
                    FUN_00467d00(b->owner->def, trace.normal);
                VectorCopy(b->owner->def->origin, mid);
            }
        }
        vec3_t end, delta;
        VectorMA(m_Camera.origin, trace.dist, dir, end);
        if (!dword_01233b64->field_2a8)
            end[2] += dword_01233b64->m_nDropHeight;
        if (reinterpret_cast<CMainFrameCamView *>(g_pParentWnd)->field_7e0)
            ((CXYWnd *)reinterpret_cast<CMainFrameCamView *>(g_pParentWnd)->field_7e0)->SetRotateMode(false);
        VectorSubtract(end, mid, delta);
        FUN_0046fd50(delta, 0);
        if (original)
        {
            b = selected_brushes.next;
            FUN_0046fbe0(true);
            FUN_0046f0b0(original, true, false, false);
            FUN_0046f0b0(b, true, false, false);
            FUN_0046ddc0();
        }
        FUN_00443f80(&selected_selbrushes);
        Undo_End();
        dword_0123348c = -1;
        return;
    }

    if (buttons == MK_LBUTTON
        || buttons == (MK_LBUTTON | MK_SHIFT)
        || buttons == (MK_LBUTTON | MK_CONTROL)
        || buttons == (MK_LBUTTON | MK_CONTROL | MK_SHIFT)
        || buttons == nMouseButton
        || buttons == (nMouseButton | MK_SHIFT)
        || buttons == (nMouseButton | MK_CONTROL)
        || buttons == (nMouseButton | MK_SHIFT | MK_CONTROL)
        || (buttons == MK_RBUTTON && AltDown()))
    {
        if (dword_01233b64->m_nMouseButtons == 2 && buttons == (MK_RBUTTON | MK_SHIFT))
        {
            Cam_MouseControl(DAT_01129940);
            return;
        }
        FUN_0042f950(1);
        vec3_t dir;
        FUN_00403ce0(x, y, dir);
        Drag_Begin(x, y, buttons, m_Camera.vright, m_Camera.vup, m_Camera.origin, dir,
                   (void (*)(int, int, int, int, float *))FUN_00403dc0);
        return;
    }
    if (buttons == MK_RBUTTON && !AltDown())
        Cam_MouseControl(DAT_01129940);
}

void Drag_MouseUp(int buttons);

void CCamWnd::Cam_MouseUp(int x, int y, int buttons)
{
    m_nCambuttonstate = 0;
    Drag_MouseUp(buttons);
    field_120 = 0;
    field_124 = 0;
    field_128 = true;
    while (ShowCursor(TRUE) < 0)
        ;
}

void CCamWnd::Cam_MouseMoved(int x, int y, int buttons)
{
    m_nCambuttonstate = buttons;
    if (!buttons)
    {
        if (DAT_01233b68.FUN_00401d30())
            dword_0123348c |= 1;
        return;
    }
    m_ptButton.x = x;
    m_ptButton.y = y;

    if (buttons == MK_RBUTTON)
    {
        if (AltDown())
        {
            if (DAT_011298b0 == 10)
            {
                float dir[3];
                FUN_00403ce0(x, y, dir);
                Drag_MouseMoved(x, y, MK_RBUTTON, m_Camera.origin, dir);
                dword_0123348c |= 1;
                return;
            }
            int cx, cy;
            Sys_GetCursorPos(&cx, &cy);
            if (cx == m_ptCursor.x && cy == m_ptCursor.y)
                return;
            field_120 += cx - m_ptCursor.x;
            field_124 += cy - m_ptCursor.y;
            cx = field_120;
            cy = field_124;
            if (cx != cx % g_qeglobals.d_gridsize || cy != cy % g_qeglobals.d_gridsize)
            {
                cx -= cx % g_qeglobals.d_gridsize;
                field_120 -= cx;
                cy -= cy % g_qeglobals.d_gridsize;
                field_124 -= cy;
                FUN_00472860((float)cx, (float)cy);
            }
            SetCursorPos(m_ptCursor.x, m_ptCursor.y);
            ShowCursor(FALSE);
            field_128 = false;
            return;
        }
    }
    else if (buttons == (MK_RBUTTON | MK_CONTROL) && AltDown())
    {
        POINT pt;
        GetCursorPos(&pt);
        if (pt.x == m_ptCursor.x && pt.y == m_ptCursor.y)
            return;
        field_120 += pt.x - m_ptCursor.x;
        field_124 += pt.y - m_ptCursor.y;
        if (field_120 != field_120 % g_qeglobals.d_gridsize || field_124 != field_124 % g_qeglobals.d_gridsize)
        {
            int dx = field_120 - field_120 % g_qeglobals.d_gridsize;
            field_120 -= dx;
            int dy = field_124 - field_124 % g_qeglobals.d_gridsize;
            field_124 -= dy;
            FUN_004733f0(FUN_00449760() * (dx / g_qeglobals.d_gridsize + dy / g_qeglobals.d_gridsize));
        }
        SetCursorPos(m_ptCursor.x, m_ptCursor.y);
        ShowCursor(FALSE);
        field_128 = false;
        return;
    }

    if ((buttons & MK_RBUTTON) && !AltDown() && dword_01233b64->m_bCameraMode == 2)
    {
        if (buttons & MK_CONTROL)
            FUN_004039e0(this);
        else
            FUN_00403920(this);
        dword_0123348c |= 1;
        return;
    }
    if (buttons == MK_RBUTTON)
    {
        if (!AltDown() && dword_01233b64->m_bCameraMode == 1)
        {
            FUN_00403720(this);
            dword_0123348c |= 1;
            return;
        }
    }
    else if (buttons == 14)
    {
        if (!AltDown())
        {
            FUN_00403840(this);
            dword_0123348c |= 1;
            return;
        }
    }
    else if (buttons == (MK_RBUTTON | MK_CONTROL))
    {
        if (!AltDown())
        {
            FUN_004039e0(this);
            dword_0123348c |= 1;
            return;
        }
    }

    GetCursorPos(&m_ptCursor);
    if (buttons & (MK_LBUTTON | MK_MBUTTON))
    {
        if (!DAT_0112993c && !DAT_0112993d)
        {
            float dir[3];
            FUN_00403ce0(x, y, dir);
            Drag_MouseMoved(x, y, buttons, m_Camera.origin, dir);
            dword_0123348c |= 0xb;
            return;
        }
        if (DAT_011298b0 == 14 || DAT_011298b0 == 15 || DAT_011298b0 == 16 || DAT_011298b0 == 17)
        {
            DAT_0112993c = false;
            DAT_0112993d = false;
            return;
        }
        if (buttons == 5 || (buttons == 9 && AltDown()) || buttons == 13)
        {
            Cam_MouseDown(x, y, buttons);
            return;
        }
        DAT_0112993c = false;
        DAT_0112993d = false;
    }
}

void CCamWnd::InitCull()
{
    m_vCull1[0] = m_Camera.vpn[0] - m_Camera.vright[0];
    m_vCull1[1] = m_Camera.vpn[1] - m_Camera.vright[1];
    m_vCull1[2] = m_Camera.vpn[2] - m_Camera.vright[2];
    m_vCull2[0] = m_Camera.vpn[0] + m_Camera.vright[0];
    m_vCull2[1] = m_Camera.vpn[1] + m_Camera.vright[1];
    m_vCull2[2] = m_Camera.vpn[2] + m_Camera.vright[2];

    for (int i = 0; i < 3; i++)
    {
        if (m_vCull1[i] > 0)
            m_nCullv1[i] = 3 + i;
        else
            m_nCullv1[i] = i;
        if (m_vCull2[i] > 0)
            m_nCullv2[i] = 3 + i;
        else
            m_nCullv2[i] = i;
    }

    FUN_00405380(this);
}

void __stdcall FUN_00405380(CCamWnd *camera)
{
    OrientationPosToLocal(&g_editorOrientation, camera->m_Camera.origin, camera->field_12c);
    OrientationDirToLocal(&g_editorOrientation, camera->m_vCull1, camera->cullNormals[0]);
    OrientationDirToLocal(&g_editorOrientation, camera->m_vCull2, camera->cullNormals[1]);
    for (int k = 0; k < 2; k++)
    {
        for (int i = 0; i < 3; i++)
        {
            if (camera->cullNormals[k][i] > 0)
                camera->cullIndices[k][i] = 3 + i;
            else
                camera->cullIndices[k][i] = i;
        }
    }
}

bool FUN_00405450(CCamWnd *camera, brush_t *brush)
{
    int i;
    float point[3];
    float d;

    if (dword_01233b64->m_bCubicClipping)
    {
        if (!dword_01233b64->m_bCullSkies && (brush->def->faces->texdef[DAT_01128d90].radMat->flags & 4))
            return false;
        float level = (float)(dword_01233b64->m_nCubicScale * 64);
        point[0] = camera->field_12c[0] - level;
        point[1] = camera->field_12c[1] - level;
        point[2] = camera->field_12c[2] - level;
        for (i = 0; i < 3; i++)
            if (brush->def->mins[i] < point[i] && brush->def->maxs[i] < point[i])
                return true;
        point[0] = level + camera->field_12c[0];
        point[1] = level + camera->field_12c[1];
        point[2] = level + camera->field_12c[2];
        for (i = 0; i < 3; i++)
            if (brush->def->mins[i] > point[i] && brush->def->maxs[i] > point[i])
                return true;
    }

    for (i = 0; i < 3; i++)
        point[i] = brush->def->mins[camera->cullIndices[0][i]] - camera->field_12c[i];
    d = DotProduct(point, camera->cullNormals[0]);
    if (d < -1)
        return true;

    for (i = 0; i < 3; i++)
        point[i] = brush->def->mins[camera->cullIndices[1][i]] - camera->field_12c[i];
    d = DotProduct(point, camera->cullNormals[1]);
    if (d < -1)
        return true;

    return false;
}



// Solid cylinder: bottom cap, top cap and side quads
void __stdcall FUN_00405640(const float *origin, float radius, const float *color, int sideCount)
{
    float xyzw[64 * 30 + 2][4];
    float normal[64 * 30 + 2][3];
    float st[64 * 30 + 2][2];
    float cosTable[64];
    float sinTable[64];
    unsigned char colors[64 * 30 + 2][4];
    unsigned short indices[64 * 30 * 6];
    GfxColor packed;
    int vertCount;
    int indexCount;
    int row, col;
    int i;

    if (sideCount > 64)
        sideCount = 64;
    sideCount &= ~1;
    float scale = 1.0f / sideCount;
    float angle = scale * 6.2831855f;
    for (i = 0; i < sideCount; i++)
        FastSinCos(i * angle, &sinTable[i], &cosTable[i]);
    re.ColorToBytes(color, &packed);

    vertCount = 0;
    for (row = 1; row < sideCount / 2; row++)
    {
        for (col = 0; col < sideCount; col++)
        {
#line 1227
            assert1(vertCount == (row - 1) * sideCount + col);
            VectorSet(normal[vertCount], cosTable[col] * sinTable[row], sinTable[col] * sinTable[row], cosTable[row]);
            VectorMA(origin, radius, normal[vertCount], xyzw[vertCount]);
            xyzw[vertCount][3] = 1.0f;
            Byte4Copy(packed.array, colors[vertCount]);
            st[vertCount][0] = row * scale;
            st[vertCount][1] = col * scale;
            vertCount++;
        }
    }
#line 1236
    assert1(vertCount == sideCount * (sideCount / 2 - 1));

    VectorSet(normal[vertCount], 0, 0, 1.0f);
    VectorMA(origin, radius, normal[vertCount], xyzw[vertCount]);
    xyzw[vertCount][3] = 1.0f;
    Byte4Copy(packed.array, colors[vertCount]);
    st[vertCount][0] = 0;
    st[vertCount][1] = 1.0f;
    vertCount++;

    VectorSet(normal[vertCount], 0, 0, -1.0f);
    VectorMA(origin, radius, normal[vertCount], xyzw[vertCount]);
    xyzw[vertCount][3] = 1.0f;
    Byte4Copy(packed.array, colors[vertCount]);
    st[vertCount][0] = 0;
    st[vertCount][1] = 0;
    vertCount++;

    indexCount = 0;
    for (row = 1; row < sideCount / 2 - 1; row++)
    {
        for (col = 0; col < sideCount; col++)
        {
            int quad[2][2];
            quad[0][0] = (row - 1) * sideCount + col;
            quad[0][1] = quad[0][0] + 1;
            quad[1][0] = quad[0][0] + sideCount;
            quad[1][1] = quad[0][0] + sideCount + 1;
            if (col == sideCount - 1)
            {
                quad[0][1] -= sideCount;
                quad[1][1] -= sideCount;
            }
            indices[indexCount + 0] = quad[0][0];
            indices[indexCount + 1] = quad[0][1];
            indices[indexCount + 2] = quad[1][0];
            indices[indexCount + 3] = quad[1][0];
            indices[indexCount + 4] = quad[0][1];
            indices[indexCount + 5] = quad[1][1];
            indexCount += 6;
        }
    }
    for (col = 0; col < sideCount; col++)
    {
        indices[indexCount + 0] = vertCount - 2;
        indices[indexCount + 1] = col + 1;
        indices[indexCount + 2] = col;
        indices[indexCount + 3] = vertCount - 1;
        indices[indexCount + 4] = (sideCount / 2 - 2) * sideCount + col;
        indices[indexCount + 5] = (sideCount / 2 - 2) * sideCount + col + 1;
        if (col == sideCount - 1)
        {
            indices[indexCount + 1] -= sideCount;
            indices[indexCount + 5] -= sideCount;
        }
        indexCount += 6;
    }
    re.DrawTris(DAT_011298d0, 3, indexCount, indices, vertCount, xyzw, normal, (unsigned int *)colors, st);
}

void __stdcall FUN_00405bb0(const float *origin, float radius, float top, float bottom, const GfxColor *color, int sideCount)
{
    float xyzw[1024][4];
    float normal[1024][3];
    float st[1024][2];
    int ring[4];
    int indexCount;
    int i;
    unsigned short indices[3060];
    unsigned char colors[1024][4];

    if (sideCount > 256)
        sideCount = 256;
    else if (sideCount < 3)
        sideCount = 3;
    ring[0] = 0;
    ring[1] = sideCount;
    ring[2] = sideCount * 2;
    ring[3] = sideCount * 3;
    for (i = 0; i < sideCount; i++)
    {
        float dir[2];
        FastSinCos((float)i * (6.2831855f / (float)sideCount), &dir[1], &dir[0]);
        VectorMA2(origin, radius, dir, xyzw[i]);
        xyzw[i][2] = top + origin[2];
        xyzw[i][3] = 1.0f;
        xyzw[ring[2] + i][0] = xyzw[i][0];
        xyzw[ring[2] + i][1] = xyzw[i][1];
        xyzw[ring[2] + i][2] = xyzw[i][2];
        xyzw[ring[2] + i][3] = xyzw[i][3];
        xyzw[ring[1] + i][0] = xyzw[i][0];
        xyzw[ring[1] + i][1] = xyzw[i][1];
        xyzw[ring[1] + i][2] = xyzw[i][2];
        xyzw[ring[1] + i][3] = xyzw[i][3];
        xyzw[ring[1] + i][2] = bottom + origin[2];
        xyzw[ring[3] + i][0] = xyzw[ring[1] + i][0];
        xyzw[ring[3] + i][1] = xyzw[ring[1] + i][1];
        xyzw[ring[3] + i][2] = xyzw[ring[1] + i][2];
        xyzw[ring[3] + i][3] = xyzw[ring[1] + i][3];
        VectorSet(normal[i], 0, 0, -1.0f);
        VectorSet(normal[ring[1] + i], 0, 0, 1.0f);
        VectorSet(normal[ring[2] + i], dir[0], dir[1], 0);
        VectorSet(normal[ring[3] + i], dir[0], dir[1], 0);
        Byte4Copy(color->array, colors[i]);
        Byte4Copy(color->array, colors[ring[1] + i]);
        Byte4Copy(color->array, colors[ring[2] + i]);
        Byte4Copy(color->array, colors[ring[3] + i]);
        Vector2Set(st[i], 0, 0);
        Vector2Set(st[ring[1] + i], 0, 0);
        Vector2Set(st[ring[2] + i], 0, 0);
        Vector2Set(st[ring[3] + i], 0, 0);
    }
    indexCount = 0;
    for (i = 2; i < sideCount; i++)
    {
        indices[indexCount + 0] = ring[0];
        indices[indexCount + 1] = i - 1;
        indices[indexCount + 2] = i;
        indices[indexCount + 3] = ring[1];
        indices[indexCount + 4] = ring[1] + i;
        indices[indexCount + 5] = ring[1] + i - 1;
        indexCount += 6;
    }
    for (i = 0; i < sideCount; i++)
    {
        indices[indexCount + 0] = ring[2] + i;
        indices[indexCount + 1] = ring[3] + i;
        int next = (i + 1) % sideCount;
        indices[indexCount + 2] = ring[3] + next;
        indices[indexCount + 3] = ring[3] + next;
        indices[indexCount + 4] = ring[2] + next;
        indices[indexCount + 5] = ring[2] + i;
        indexCount += 6;
    }
#line 1371
    assert1(indexCount == (sideCount * 2 + (sideCount - 2) * 2) * 3);
    re.DrawTris(dword_011298c8, 3, indexCount, indices, sideCount * 4, xyzw, normal, (unsigned int *)colors, st);
}

void __stdcall FUN_004061f0(brush_t *brush, CCamWnd *camera);
void __stdcall FUN_004063b0(brush_t *brush, CCamWnd *camera);

void __stdcall FUN_00406050(const float *origin, float radius, float height, int segments)
{
    float ring[256][3];
    GfxPointVertex verts[512];
    if (segments > 256)
        segments = 256;
    else if (segments < 3)
        segments = 3;
    int i;
    for (i = 0; i < segments; i++)
    {
        float dir[2];
        FastSinCos((float)i * (6.2831855f / (float)segments), &dir[1], &dir[0]);
        VectorMA2(origin, radius, dir, ring[i]);
        ring[i][2] = height + origin[2];
    }
    unsigned int color;
    int count = 0;
    re.ColorToBytes(colorWhite, &color);
    for (i = 1; i < segments; i++)
        count = R_Add3DLine(verts, ring[i - 1], ring[i], &color, 1, count, 0x2000);
    count = R_Add3DLine(verts, ring[segments - 1], ring[0], &color, 1, count, 0x2000);
    if (count)
        re.AddLines(count / 2, 1, verts);
}

void __stdcall FUN_004061f0(brush_t *brush, CCamWnd *camera)
{
    CCamWnd **keep = &camera;
    if (FUN_0044f5d0(brush))
        return;
    float origin[3], color[4];
    Vec3Avg(brush->def->mins, brush->def->maxs, origin);
#line 1424
    assert(brush->owner->def == brush->def->owner);
    atof(ValueForKey(brush->owner->def->epairs, "light"));
    color[0] = 1.0f;
    color[1] = 1.0f;
    color[2] = 1.0f;
    CString colorString(ValueForKey(brush->owner->def->epairs, "_color"));
    if (colorString.GetLength() > 0)
    {
        float r, g, b;
        if (sscanf(colorString, "%f %f %f", &r, &g, &b) == 3)
        {
            color[0] = r;
            color[1] = g;
            color[2] = b;
        }
    }
    color[3] = 1.0f;
    color[0] *= 0.125f;
    color[1] *= 0.125f;
    color[2] *= 0.125f;
    float radius = (float)atof(ValueForKey(brush->owner->def->epairs, "radius"));
    FUN_00405640(origin, radius, color, 32);
}

#line 1461
void __stdcall FUN_004063b0(brush_t *brush, CCamWnd *camera)
{
    assert(brush->owner->def == brush->def->owner);
    CCamWnd **keep = &camera;
    float radius = (float)atof(ValueForKey(brush->owner->def->epairs, "radius"));
    if (!(radius <= 0))
    {
        float height;
        entity_t *e = brush->owner->def;
        if (!(e->eclass->flags & 0x80))
        {
            height = (float)atof(ValueForKey(e->epairs, "height"));
            if (height <= 0)
                height = 80.0f;
        }
        else
            height = 32.0f;
        GfxColor color;
        FUN_00451c00(brush, &color.packed);
        color.array[3] = 0x40;
        e = brush->owner->def;
        vec3_t origin;
        origin[0] = e->origin[0];
        origin[1] = e->origin[1];
        origin[2] = e->origin[2];
        origin[2] += e->eclass->mins[2];
        FUN_00405bb0(origin, radius, height, 0, &color, 32);
        FUN_00405bb0(origin, radius, 0, height, &color, 32);
    }
}

#line 1501
void __stdcall FUN_004064f0(brush_t *brush, CCamWnd *camera)
{
    assert(brush->owner->def == brush->def->owner);
    CCamWnd **keep = &camera;
    float radius = (float)atof(ValueForKey(brush->owner->def->epairs, "radius"));
    if (!(radius <= 0))
    {
        float height;
        entity_t *e = brush->owner->def;
        if (!(e->eclass->flags & 0x80))
        {
            height = (float)atof(ValueForKey(e->epairs, "height"));
            if (height <= 0)
                height = 80.0f;
        }
        else
            height = 32.0f;
        e = brush->owner->def;
        vec3_t origin;
        origin[0] = e->origin[0];
        origin[1] = e->origin[1];
        origin[2] = e->origin[2];
        origin[2] += e->eclass->mins[2];
        FUN_00406050(origin, radius, height, 32);
        FUN_00406050(origin, radius, 0, 32);
    }
}


void __stdcall FUN_00406610(CCamWnd *camera)
{
    float axis[3][3];
    float fovX, fovY;
    float width, height;
    GfxColor color;
    int mode;
    brush_t *brush;
    brush_t *list;
    int i;
    int count;
    GfxPointVertex lineVerts[1362];
    unsigned short indices[2043];
    unsigned char vertColors[1362][4];
    float vertSt[1362][2];
    float vertXyzw[1362][4];
    float vertNormal[1362][3];
    float dirs[4][3];
    float quad[4][4];

    if (active_brushes.next == NULL)
        return;

    FUN_004035a0(camera);

    axis[0][0] = camera->m_Camera.vpn[0];
    axis[0][1] = camera->m_Camera.vpn[1];
    axis[0][2] = camera->m_Camera.vpn[2];
    axis[1][0] = -camera->m_Camera.vright[0];
    axis[1][1] = -camera->m_Camera.vright[1];
    axis[1][2] = -camera->m_Camera.vright[2];
    axis[2][0] = camera->m_Camera.vup[0];
    axis[2][1] = camera->m_Camera.vup[1];
    axis[2][2] = camera->m_Camera.vup[2];

    width = (float)camera->m_Camera.width;
    height = (float)camera->m_Camera.height;
    if (width > height)
    {
        fovX = 90.0f;
        fovY = atan2(height, width) * 360.0f / 3.1415927f;
    }
    else
    {
        fovX = atan2(width, height) * 360.0f / 3.1415927f;
        fovY = 90.0f;
    }
    float *origin = camera->m_Camera.origin;
    re.SetupCamera(origin, axis, fovX, fovY);

    camera->InitCull();

    mode = 3;
    switch (camera->m_Camera.drawMode)
    {
    case 0:
        mode = 30;
        break;
    case 1:
        mode = 3;
        break;
    case 2:
        mode = 27;
        break;
    case 3:
        mode = 28;
        break;
    }

    re.BeginBrushes();
    for (brush = active_brushes.next; brush != &active_brushes; brush = brush->next)
    {
        if (FUN_00405450(camera, brush))
            continue;
        if (FUN_0044f5d0(brush))
            continue;
#line 1615
        assert(brush->owner->def == brush->def->owner);
        assert(brush->owner->def && brush->owner->def->eclass);
        re.ColorToBytes(brush->owner->def->eclass->color, &color.packed);
        FUN_0045d7f0(brush, -1, 0, mode, 0, mode, &color.packed, 1, 0);
    }
    FUN_0040bff0();
    re.EndBrushes();

    re.BeginBrushes();
    for (brush = active_brushes.next; brush != &active_brushes; brush = brush->next)
    {
        if (FUN_00405450(camera, brush))
            continue;
        if (FUN_0044f5d0(brush))
            continue;
        if (!(brush->owner->def->eclass->flags & 0x20))
            continue;
        if (!strncmp(brush->owner->def->eclass->name, "node_scr", 8))
            continue;
        entity_t *e = brush->owner->def;
        if (!FUN_00465d80(e, "targetname"))
            continue;
        const char *targetname = ValueForKey(e->epairs, "targetname");
        if (!strncmp(targetname, "auto", 4))
            continue;
        re.ColorToBytes(colorGreen, &color.packed);
        FUN_0045d7f0(brush, -1, 0, 30, 0, 30, &color.packed, 2, 1);
    }
    re.EndBrushes();

    if (!dword_01129938)
        re.field_94(color_011297b8);

    re.BeginBrushes();
    if (DAT_0109fe5e && dword_01233464)
        list = dword_01233464;
    else
        list = &selected_brushes;
    for (brush = list->next; brush != list; brush = brush->next)
    {
        if (FUN_00405450(camera, brush))
            continue;
#line 1661
        assert(brush->owner->def == brush->def->owner);
        re.ColorToBytes(brush->owner->def->eclass->color, &color.packed);
        FUN_0045d7f0(brush, -1, 0, mode, 0, mode, &color.packed, (dword_01233b64->m_bThickLines != 0) + 1, 1);
        if (brush->owner->def->eclass->flags & 0xc0)
            FUN_004064f0(brush, camera);
    }
    re.EndBrushes();

    if (!dword_01129938)
    {
        re.field_94(0);
        count = g_SelectedFaces.GetSize();
        if (count > 0)
        {
            re.field_94(0);
            re.ColorToBytes(color_01129808, &color.packed);
            int indexCount = 0;
            int vertCount = 0;
            for (i = 0; i < count; i++)
            {
                SelFace selFace = g_SelectedFaces[i];
#line 1685
                assert(selFace.face == &selFace.brush->faces[selFace.index]);
                FUN_0045def0(&vertCount, &selFace.brush->def->faces[selFace.index], &color.packed, &indexCount, 2043, indices, 1362,
                             vertXyzw, vertNormal, (unsigned int *)vertColors, vertSt);
            }
            if (indexCount && vertCount)
                re.DrawTris(dword_011298c8, 3, indexCount, indices, vertCount, vertXyzw, vertNormal, (unsigned int *)vertColors, vertSt);
        }
    }

    for (brush = list->next; brush != list; brush = brush->next)
    {
#line 1696
        assert(brush->owner->def == brush->def->owner);
        if (brush->owner->def->eclass->flags & 1)
            FUN_004061f0(brush, camera);
        else
            FUN_004063b0(brush, camera);
    }

    for (brush = active_brushes.next; brush != &active_brushes; brush = brush->next)
    {
        if (FUN_00405450(camera, brush))
            continue;
        if (FUN_0044f5d0(brush))
            continue;
#line 1711
        assert(brush->owner->def == brush->def->owner);
        assert(brush->owner->def && brush->owner->def->eclass);
        if (brush->owner->def->eclass->flags & 0xc0)
            FUN_004063b0(brush, camera);
    }

    if (!dword_01129934)
    {
        re.ClearScreen(6, colorBlack, 1.0f, 0);
        re.ColorToBytes(colorWhite, &color.packed);
        re.BeginBrushes();
        for (brush = list->next; brush != list; brush = brush->next)
            FUN_0045d7f0(brush, -1, 0, 30, 0, 30, &color.packed, 1, 1);
        re.EndBrushes();
        count = g_SelectedFaces.GetSize();
        if (count)
        {
            int lines = 0;
            for (i = 0; i < count; i++)
            {
                SelFace selFace = g_SelectedFaces[i];
#line 1734
                assert(selFace.face == &selFace.brush->faces[selFace.index]);
                face_t *face = &selFace.brush->def->faces[selFace.index];
                if (face->field_a0)
                    lines = FUN_0045d9a0(face, -1, &color.packed, 1, lines, 1362, lineVerts);
            }
            if (lines)
                re.AddLines(lines / 2, 1, lineVerts);
        }
    }

    FUN_0040c210();

    idPointListInterface *selectObject = dword_011298b4;
    if (selectObject && (DAT_011298b0 == 8 || DAT_011298b0 == 9))
    {
        count = selectObject->selectedPoints.Num();
        for (i = 0; i < count; i++)
            selectObject->getPoint(selectObject->selectedPoints[i]);
    }

    if (dword_011298ec == (void *)FUN_00403dc0 && (DAT_011298b0 == 5 || DAT_011298b0 == 14 || DAT_011298b0 == 15
        || DAT_011298b0 == 16 || DAT_011298b0 == 17 || DAT_011298b0 == 12 || DAT_011298b0 == 13))
    {
        int x1, x2, y1, y2;
        if (dword_011298dc < dword_011298e0)
        {
            x1 = dword_011298dc;
            x2 = dword_011298e0;
        }
        else
        {
            x1 = dword_011298e0;
            x2 = dword_011298dc;
        }
        if (dword_011298e4 < dword_011298e8)
        {
            y1 = dword_011298e4;
            y2 = dword_011298e8;
        }
        else
        {
            y1 = dword_011298e8;
            y2 = dword_011298e4;
        }
        camera->FUN_00403ce0(x1, y1, dirs[0]);
        camera->FUN_00403ce0(x1, y2, dirs[1]);
        camera->FUN_00403ce0(x2, y2, dirs[2]);
        camera->FUN_00403ce0(x2, y1, dirs[3]);
        for (i = 0; i < 4; i++)
        {
            float scale = 4.001f / DotProduct(dirs[i], camera->m_Camera.vpn);
            quad[i][0] = dirs[i][0] * scale + origin[0];
            quad[i][1] = dirs[i][1] * scale + origin[1];
            quad[i][2] = dirs[i][2] * scale + origin[2];
            quad[i][3] = 1.0f;
        }
        FUN_0040c4a0(quad);
    }

    if (camera->field_128)
    {
        if (!SendMessageA(dword_01233fb4, BM_GETCHECK, 0, 0) || IsWindowVisible(dword_01233b84))
        {
            if (DAT_01233b68.FUN_00401d90() != 6)
            {
                if (!(FUN_00401b80() >= FUN_00401bd0()))
                {
                    RECT rect;
                    POINT pt;
                    float dir[3];
                    float hit[3];
                    GetCursorPos(&pt);
                    ScreenToClient(camera->m_hWnd, &pt);
                    GetClientRect(camera->m_hWnd, &rect);
                    if (pt.x >= rect.left && pt.x < rect.right && pt.y >= rect.top && pt.y < rect.bottom)
                    {
                        camera->FUN_00403ce0(pt.x, rect.bottom - pt.y, dir);
                        if (FUN_0042af90(origin, NULL, dir, hit))
                            FUN_0042e290(hit);
                    }
                }
            }
        }
    }

    FUN_0045f7e0();
}

void CCamWnd::OnSize(UINT type, int cx, int cy)
{
    CWnd::OnSize(type, cx, cy);
    CRect rect;
    GetClientRect(rect);
    int width = rect.right;
    int height = rect.bottom;
    m_Camera.width = width;
    m_Camera.height = height;
    if (re.ResizeWindow)
        re.ResizeWindow(dword_010bcd58, width, height);
    Invalidate(FALSE);
}

// Retail one-byte RET bodies verified with MSVC 7.1. Original entry-point ownership/signatures remain provisional.
extern "C" void FUN_00407550() {}

void CCamWnd::OnKeyUp(UINT key, UINT repeat, UINT flags)
{
    FUN_004137d0(g_pParentWnd, key);
}

BOOL CCamWnd::OnMouseWheel(UINT flags, short delta, CPoint point)
{
    return g_pParentWnd->OnMouseWheel(flags, delta, point);
}

void CCamWnd::OnSysKeyDown(UINT key, UINT repeat, UINT flags)
{
    g_pParentWnd->OnKeyDown(key, repeat, flags);
}

extern "C" void FUN_004077c0() {}

// 0x004076e0: splines.h drawSelection, glBox call not in this build
void idPointListInterface::drawSelection()
{
    int count = selectedPoints.Num();
    for (int i = 0; i < count; i++)
        getPoint(selectedPoints[i]);
}

// 0x004077d0: four words stored in a row
struct CamWords4
{
    float v[4];
    void FUN_004077d0(float a, float b, float c, float d);
};

void CamWords4::FUN_004077d0(float a, float b, float c, float d)
{
    v[0] = a;
    v[1] = b;
    v[2] = c;
    v[3] = d;
}

// 0x00407ba0
extern "C" int FUN_00407ba0() { return 3; }

// 0x00407c90: two components of start + scale * dir
void FUN_00407c90(float scale, const float *start, const float *dir, float *out)
{
    out[0] = scale * dir[0] + start[0];
    out[1] = scale * dir[1] + start[1];
}

// 0x00407d10, 0x00407d30, 0x00407d50: vector helpers kept out of line
void FUN_00407d10(const float *a, const float *b, float *out)
{
    out[0] = a[0] + b[0];
    out[1] = a[1] + b[1];
    out[2] = a[2] + b[2];
}

void FUN_00407d30(const float *a, const float *b, float *out)
{
    out[0] = a[0] - b[0];
    out[1] = a[1] - b[1];
    out[2] = a[2] - b[2];
}

float FUN_00407d50(const float *a, const float *b)
{
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}

// 0x00407d70
char *FUN_00407d70(char *p) { return p + 0x54; }

// 0x00407e80, 0x00407e90
int FUN_00407e80(char *p) { return *(int *)(p + 0xf4); }
char FUN_00407e90(char *p) { return p[0x18]; }

// 0x00407ec0
void __stdcall FUN_00407ec0(CMainFrame *frame, UINT key, bool down, UINT repeat, UINT flags)
{
    if (down)
        frame->OnKeyDown(key, repeat, flags);
    else
        FUN_004137d0(frame, key);
}

// 0x00407f40
void FUN_00407f40(const float *src, float *dst)
{
    dst[0] = src[0];
    dst[1] = src[1];
    dst[2] = src[2];
}
