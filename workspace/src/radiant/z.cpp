#include "stdafx.h"
#include <math.h>
#include "../universal/com_math.h"
#include <stdio.h>
#include "../universal/assertive.h"

struct z_t
{
	int cursory;
	int cursorx;
	int width;
	int height;
	int timing;
	float origin[3];
	float scale;
};
extern z_t z;

struct GfxPointVertex
{
	float xyz[3];
	unsigned char color[4];
};

struct ZEclass { unsigned char pad_00[0x24]; float color[4]; };
struct ZEntityDef { unsigned char pad_00[0x08]; void *owner; unsigned char pad_0c[0x44]; ZEclass *eclass; };
struct ZEntity { unsigned char pad_00[0x08]; ZEntityDef *def; };
struct brushdef_t { unsigned char pad_00[0x08]; void *owner; unsigned char pad_0c[0x14]; float mins[3]; float maxs[3]; };
struct brush_t { brush_t *prev; brush_t *next; ZEntity *owner; unsigned char pad_0c[0x08]; brushdef_t *def; };
class CPrefsDlg { public: unsigned char pad_00[0x2b0]; int m_nMouseButtons; };
class CCamWnd { public: unsigned char pad_00[0x68]; float field_68; };
class CMainFrame { public: unsigned char pad_00[0x78c]; CCamWnd *m_pCamWnd; };

#include "refexport.h"













extern brush_t selected_brushes;
extern brush_t active_brushes;
extern CPrefsDlg *g_PrefsDlg;
extern CMainFrame *g_pParentWnd;
extern unsigned g_nUpdateBits;
extern bool DAT_0112993c;
extern bool DAT_0112993d;
extern int d_showgrid;
extern int d_gridsize;
extern int g_font;
extern float region_mins[3];
extern float region_maxs[3];
extern float g_colorGridBack[4];
extern float g_colorGridMinor[4];
extern float g_colorGridMajor[4];
extern float g_colorGridText[4];
extern float g_colorCamera[4];
extern float g_colorSelected[4];
extern float g_colorBrushes[4];
struct orientation_t { float origin[3]; float axis[3][3]; };
struct qeglobals_t;
extern qeglobals_t g_qeglobals;
#define QE_ORIENT (*(orientation_t *)((char *)&g_qeglobals + 0x6cc3c))
extern int g_zAxisInit;

#define assert1(expr)  { static bool s_assertDisable; if (!(expr) && !s_assertDisable) { switch (FUN_0047d980(#expr, __FILE__, __LINE__, 1, 1)) { case 0: DebugBreak(); break; case 2: s_assertDisable = true; break; } } }
#define ARRAY_COUNT(a) (sizeof(a) / sizeof(a[0]))
void Sys_GetCursorPos(int *x, int *y);
static __forceinline bool AltDown()
{
    return (unsigned)GetAsyncKeyState(VK_MENU) >> 15 & 1;
}
void Drag_Begin(int x, int y, int buttons, const float *xaxis, const float *yaxis, const float *origin, const float *dir,
                void (*pfnDragRect)(int, int, int, int, float *));
void Z_MouseDown(int x, int y, int buttons);
void Drag_MouseUp(int buttons);
void Drag_MouseMoved(int x, int y, int buttons, float *origin, float *dir);
int R_Add3DLine(GfxPointVertex *verts, const float *p1, const float *p2, const void *color, int width, int vertCount, int maxVertCount);
int FUN_0040bf80(float x0, float y0, float x1, float y1, const void *color, int width, int vertCount, int maxVertCount, GfxPointVertex *verts);
struct faceRender_t;
faceRender_t *FUN_00458fa0(const float *origin, const float *dir, brush_t *b, float *dist, float *outNormal);
bool FUN_0045d090(const brushdef_t *b, float *color, const float *defaultColor);
void OrientationPosToWorld(const orientation_t *orient, const float *pos, float *out);

// 0x0047aea0 (41 B)
void Z_Init(void)
{
	z.origin[0] = 0;
	z.origin[1] = 20;
	z.origin[2] = 46;
	z.scale = 1.0f;
}

// 0x0047aed0: pick ray for a z view drag at window row y
void FUN_0047aed0(int y, float *origin, float *dir)
{
	VectorCopy(z.origin, origin);
	origin[2] += (y - z.height / 2) / z.scale;
	origin[1] = -262144.0f;
	brush_t *b = selected_brushes.next;
	if (b != &selected_brushes)
		origin[0] = (b->def->mins[0] + b->def->maxs[0]) * 0.5f;
	VectorSet(dir, 0, 1, 0);
}

// 0x0047af50
void Z_MouseDown(int x, int y, int buttons)
{
	int cx, cy;
	float vup[3], vright[3], org[3], dir[3];

	Sys_GetCursorPos(&cx, &cy);
	z.cursorx = cx;
	z.cursory = cy;
	vup[0] = 0;
	vup[1] = 0;
	vup[2] = 1.0f / z.scale;
	FUN_0047aed0(y, org, dir);
	vright[0] = 0;
	vright[1] = 0;
	vright[2] = 0;

	int nMouseButton = g_PrefsDlg->m_nMouseButtons == 2 ? MK_RBUTTON : MK_MBUTTON;
	if (buttons == MK_LBUTTON || buttons == (MK_LBUTTON | MK_SHIFT) || buttons == MK_MBUTTON
		|| buttons == (nMouseButton | MK_SHIFT | MK_CONTROL))
	{
		Drag_Begin(x, y, buttons, vright, vup, org, dir, 0);
		return;
	}
	if (buttons == (MK_CONTROL | nMouseButton) || buttons == (MK_CONTROL | MK_LBUTTON))
	{
		g_pParentWnd->m_pCamWnd->field_68 = org[2];
		g_nUpdateBits |= 0xd;
	}
}

// 0x0047b030 (8 B)
void Z_MouseUp(int x, int y, int buttons)
{
	Drag_MouseUp(buttons);
}

// 0x0047b040
void Z_MouseMoved(int x, int y, int buttons)
{
	if (!buttons)
		return;
	if (buttons == MK_LBUTTON)
	{
		if (DAT_0112993c || DAT_0112993d)
		{
			// same test as XY_MouseMoved, never true here
			if (buttons == 5 || buttons == 9 && AltDown() || buttons == 13)
			{
				Z_MouseDown(x, y, buttons);
				return;
			}
			DAT_0112993c = false;
			DAT_0112993d = false;
			return;
		}
		float origin[3], dir[3];
		FUN_0047aed0(y, origin, dir);
		Drag_MouseMoved(x, y, 1, origin, dir);
		g_nUpdateBits |= 0x10a;
		return;
	}
	if (buttons == MK_RBUTTON)
	{
		int cx, cy;
		Sys_GetCursorPos(&cx, &cy);
		if (cy != z.cursory)
		{
			z.origin[2] += (float)(cy - z.cursory);
			SetCursorPos(z.cursorx, z.cursory);
			g_nUpdateBits |= 8;
		}
		return;
	}
	int nMouseButton = g_PrefsDlg->m_nMouseButtons == 2 ? MK_RBUTTON : MK_MBUTTON;
	if (buttons == (nMouseButton | MK_CONTROL) || buttons == (MK_LBUTTON | MK_CONTROL))
	{
		g_pParentWnd->m_pCamWnd->field_68 = (float)(y - z.height / 2) / z.scale;
		g_nUpdateBits |= 0xd;
	}
}

// 0x0047b180
void Z_DrawGrid(void)
{
	GfxPointVertex verts[0x552];
	char text[32];
	unsigned color;
	vec3_t pts[2];
	float zz;

	int w = (int)(z.width * 0.5f / z.scale);
	int h = (int)(z.height * 0.5f / z.scale);
	float zb = z.origin[2] - h;
	if (zb < region_mins[2])
		zb = region_mins[2];
	zb = floorf(zb / 64) * 64;
	float zt = z.origin[2] + h;
	if (zt > region_maxs[2])
		zt = region_maxs[2];
	zt = ceilf(zt / 64) * 64;

	re.ColorToBytes(g_colorGridMajor, &color);
	VectorSet(pts[0], 0, zb, 0);
	VectorSet(pts[1], 0, zt, 0);
	OrientationPosToWorld(&QE_ORIENT, pts[0], verts[0].xyz);
	OrientationPosToWorld(&QE_ORIENT, pts[1], verts[1].xyz);
	*(unsigned *)verts[0].color = color;
	*(unsigned *)verts[1].color = color;
	int vertCount = 2;
	for (zz = zb; zz < zt; zz += 64)
	{
		VectorSet(pts[0], -w, zz, 0);
		VectorSet(pts[1], w, zz, 0);
		vertCount = R_Add3DLine(verts, pts[0], pts[1], &color, 1, vertCount, 0x552);
	}

	if (d_showgrid && d_gridsize * z.scale >= 4 && !Vector4Compare(g_colorGridMinor, g_colorGridBack))
	{
		re.ColorToBytes(g_colorGridMinor, &color);
		for (zz = zb; zz < zt; zz += d_gridsize)
		{
			if ((int)zz & 63)
			{
				VectorSet(pts[0], -w, zz, 0);
				VectorSet(pts[1], w, zz, 0);
				vertCount = R_Add3DLine(verts, pts[0], pts[1], &color, 1, vertCount, 0x552);
			}
		}
	}
	if (vertCount)
		re.AddLines(vertCount / 2, 1, verts);

	vec3_t pos, axis[2];
	VectorSet(pos, 1 - w, 0, 0);
	VectorSet(axis[0], 1.0f / z.scale, 0, 0);
	VectorSet(axis[1], 0, -1.0f / z.scale, 0);
	for (zz = zb; zz < zt; zz += 64)
	{
		sprintf(text, "%i", (int)zz);
		pos[1] = zz;
		re.DrawText(text, g_font, pos, axis[0], axis[1], g_colorGridText);
	}
}

// 0x0047b6c0
void ZDrawCameraIcon(void)
{
	GfxPointVertex verts[16];
	unsigned color;
	float x = 0.0f;
	int xCam = z.width / 4;
	float y = g_pParentWnd->m_pCamWnd->field_68;

	re.ColorToBytes(g_colorCamera, &color);
	int vertCount = 0;
	vertCount = FUN_0040bf80(x - xCam, y, x, y + 8, &color, 1, vertCount, 16, verts);
	vertCount = FUN_0040bf80(x + xCam, y, x, y + 8, &color, 1, vertCount, 16, verts);
	vertCount = FUN_0040bf80(x + xCam, y, x, y - 8, &color, 1, vertCount, 16, verts);
	vertCount = FUN_0040bf80(x - xCam, y, x, y - 8, &color, 1, vertCount, 16, verts);
	vertCount = FUN_0040bf80(x - xCam, y, x + xCam, y, &color, 1, vertCount, 16, verts);
	vertCount = FUN_0040bf80(x + xCam, y, x + xCam, y - 48, &color, 1, vertCount, 16, verts);
	vertCount = FUN_0040bf80(x - xCam, y - 48, x + xCam, y - 48, &color, 1, vertCount, 16, verts);
	vertCount = FUN_0040bf80(x - xCam, y - 48, x - xCam, y, &color, 1, vertCount, 16, verts);
#line 278
	assert1( vertCount == ARRAY_COUNT( verts ) );
	if (vertCount)
		re.AddLines(vertCount / 2, 1, verts);
}

// 0x0047ba90
void Z_Draw(void)
{
	GfxPointVertex lineVerts[681];
	GfxPointVertex boxVerts[681];
	brush_t *brush;
	unsigned color, lineColor;
	float top, bottom;
	vec4_t brushColor;
	vec3_t orgTop, orgBottom, dirDown, dirUp;
	vec3_t origin;
	float axis[3][3];

	int w = z.width / 3;
	if (!active_brushes.next)
		return;

	VectorSet(origin, 0, z.origin[2], 0);
	VectorSet(axis[0], 0, 0, 1);
	VectorSet(axis[1], -1, 0, 0);
	VectorSet(axis[2], 0, 1, 0);
	re.SetupZ(origin, axis[0], z.scale);
	Z_DrawGrid();

	VectorSet(dirUp, 0, 0, 1);
	VectorSet(dirDown, 0, 0, -1);
	VectorCopy(z.origin, orgTop);
	orgTop[2] = 131072.0f;
	VectorCopy(z.origin, orgBottom);
	orgBottom[2] = -131072.0f;

	re.ColorToBytes(g_colorBrushes, &color);
	int boxCount = 0;
	int width = (int)(w * 2 * z.scale);
	int lineCount = 0;
	for (brush = active_brushes.next; brush != &active_brushes; brush = brush->next)
	{
		if (brush->def->mins[0] >= z.origin[0] || brush->def->maxs[0] <= z.origin[0]
			|| brush->def->mins[1] >= z.origin[1] || brush->def->maxs[1] <= z.origin[1])
			continue;
		if (!FUN_00458fa0(orgTop, dirDown, brush, &top, NULL))
			continue;
		top = 131072.0f - top;
		if (!FUN_00458fa0(orgBottom, dirUp, brush, &bottom, NULL))
			continue;
		bottom = bottom - 131072.0f;
#line 350
		assert( brush->owner );
		assert( brush->owner->def );
		assert( brush->owner->def == brush->def->owner );
		assert( brush->owner->def->eclass );
		brushColor[0] = brush->owner->def->eclass->color[0];
		brushColor[1] = brush->owner->def->eclass->color[1];
		brushColor[2] = brush->owner->def->eclass->color[2];
		brushColor[3] = brush->owner->def->eclass->color[3];
		FUN_0045d090(brush->def, brushColor, brushColor);
		re.ColorToBytes(brushColor, &lineColor);
		lineCount = FUN_0040bf80(0, bottom, 0, top, &lineColor, width, lineCount, 681, lineVerts);
		boxCount = FUN_0040bf80(-w, bottom, w, bottom, &color, 1, boxCount, 681, boxVerts);
		boxCount = FUN_0040bf80(w, bottom, w, top, &color, 1, boxCount, 681, boxVerts);
		boxCount = FUN_0040bf80(w, top, -w, top, &color, 1, boxCount, 681, boxVerts);
		boxCount = FUN_0040bf80(-w, top, -w, bottom, &color, 1, boxCount, 681, boxVerts);
	}
	if (lineCount)
		re.AddLines(lineCount / 2, width, lineVerts);
	lineCount = 0;
	if (boxCount)
		re.AddLines(boxCount / 2, 1, boxVerts);
	boxCount = 0;

	re.ColorToBytes(g_colorSelected, &color);
	for (brush = selected_brushes.next; brush != &selected_brushes; brush = brush->next)
	{
		if (brush->def->mins[0] < z.origin[0] && brush->def->maxs[0] > z.origin[0]
			&& brush->def->mins[1] < z.origin[1] && brush->def->maxs[1] > z.origin[1])
		{
			if (FUN_00458fa0(orgTop, dirDown, brush, &top, NULL))
			{
				top = 131072.0f - top;
				if (FUN_00458fa0(orgBottom, dirUp, brush, &bottom, NULL))
				{
				bottom -= 131072.0f;
#line 382
				assert( brush->owner );
				assert( brush->owner->def );
				assert( brush->owner->def == brush->def->owner );
				assert( brush->owner->def->eclass );
				brushColor[0] = brush->owner->def->eclass->color[0];
				brushColor[1] = brush->owner->def->eclass->color[1];
				brushColor[2] = brush->owner->def->eclass->color[2];
				brushColor[3] = brush->owner->def->eclass->color[3];
				FUN_0045d090(brush->def, brushColor, brushColor);
				re.ColorToBytes(brushColor, &lineColor);
				lineCount = FUN_0040bf80(0, bottom, 0, top, &lineColor, width, lineCount, 681, lineVerts);
				}
			}
		}
		top = brush->def->maxs[2];
		bottom = brush->def->mins[2];
		boxCount = FUN_0040bf80(-w, bottom, w, bottom, &color, 1, boxCount, 681, boxVerts);
		boxCount = FUN_0040bf80(w, bottom, w, top, &color, 1, boxCount, 681, boxVerts);
		boxCount = FUN_0040bf80(w, top, -w, top, &color, 1, boxCount, 681, boxVerts);
		boxCount = FUN_0040bf80(-w, top, -w, bottom, &color, 1, boxCount, 681, boxVerts);
	}
	if (lineCount)
		re.AddLines(lineCount / 2, width, lineVerts);
	if (boxCount)
		re.AddLines(boxCount / 2, 1, boxVerts);
	ZDrawCameraIcon();
}
