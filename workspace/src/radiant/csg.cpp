#include <windows.h>
#include "../universal/assertive.h"

struct eclass_t { unsigned char pad[8]; int fixedsize; };
struct entity_s_def { unsigned char pad[0x50]; eclass_t *eclass; };
struct entity_s { unsigned char pad[8]; entity_s_def *def; };
struct winding_t;
struct plane_t { float normal[3]; int type; double dist; };
struct radmat_t { int pad0; const char *name; unsigned char pad[0x14]; int compileFlags; int surfaceFlags; };
struct texdef_t { radmat_t *radMat; unsigned char pad[24]; };
struct face_t { float planepts[3][3]; texdef_t texdef[3]; unsigned char pad[8]; plane_t plane; unsigned char pad0[8]; winding_t *w; unsigned char pad1[4]; };
struct brushdef_t { unsigned char pad0[8]; entity_s_def *owner; unsigned char pad1[0x2c]; int faceCount; face_t *faces; unsigned char pad2[4]; void *patch; };
struct brush_t { brush_t *prev; brush_t *next; entity_s *owner; unsigned char pad0[8]; brushdef_t *def; int faceCount; unsigned char pad1[4]; void *patch; unsigned char pad2[2]; unsigned char hiddenBrush; };
struct qeglobals_t { unsigned char pad0[0x18]; int d_gridsize; unsigned char pad1[0x6c060]; int activeMaterial; };
extern qeglobals_t g_qeglobals;
extern brush_t selected_brushes;
extern int g_nUpdateBits;
struct brushdef_t; struct entity_t;
void FUN_00455cf0(brushdef_t *b, const face_t *f, brushdef_t **front, brushdef_t **back);
void FUN_00467240(brushdef_t *b);
void FUN_00458af0(brushdef_t *b);
brush_t *FUN_00458440(brushdef_t *def, entity_t *owner);
void FUN_00459210(brush_t *b, brush_t *list);
void Brush_Free(brush_t *b);
void FUN_0045f8b0()
{
    brush_t *b, *next;
    for (b = selected_brushes.next; b != &selected_brushes; b = next)
    {
        next = b->next;
        entity_s *owner = b->owner;
        brushdef_t *def = b->def;
        assert(b->owner->def == b->def->owner);
        if (def->owner->eclass->fixedsize || b->patch || b->hiddenBrush)
            continue;
        for (int i = 0; i < def->faceCount; i++)
        {
            face_t *f = &def->faces[i];
            float grid = (float)g_qeglobals.d_gridsize;
            face_t split = *f;
            float move[3];
            move[0] = grid * f->plane.normal[0];
            move[1] = grid * f->plane.normal[1];
            move[2] = grid * f->plane.normal[2];
            for (int j = 0; j < 3; j++)
            {
                split.planepts[j][0] -= move[0];
                split.planepts[j][1] -= move[1];
                split.planepts[j][2] -= move[2];
            }
            brushdef_t *front, *back;
            FUN_00455cf0(def, &split, &front, &back);
            if (back)
            {
                FUN_00467240(back);
                FUN_00458af0(back);
            }
            if (front)
            {
                FUN_00459210(FUN_00458440(front, (entity_t *)owner), &selected_brushes);
            }
        }
        Brush_Free(b);
    }
    g_nUpdateBits = -1;
}







// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
#include <string.h>
struct facePlane_t;
bool FUN_00447a50(const facePlane_t *a, const facePlane_t *b, bool flip);
bool FUN_004481e0(const winding_t *w1, const winding_t *w2, const float normal1[3], const float normal2[3], float dist1, float dist2);
face_t *Face_Alloc(brushdef_t *b, const face_t *f);
void FUN_004671b0(entity_t *e, brushdef_t *b);
void FUN_0045a220(brushdef_t *b, bool snap);
extern int DAT_01128d90;
#define PLANE(f) ((const facePlane_t *)&(f)->plane)





// Q3 Brush_MergeList: one brush from the outer faces of every brush in the list
brush_t *FUN_0045fb40(brush_t *brushlist, bool onlyshape)
{
    brush_t *brush1, *brush2, *brush3;
    face_t *face1, *face2, *face3;
    int i, j, k, n;

    if (!brushlist)
        return NULL;
    for (brush1 = brushlist; brush1; brush1 = brush1->next)
    {
        for (i = 0, face1 = brush1->def->faces; i < brush1->def->faceCount; i++, face1++)
        {
            for (brush2 = brushlist; brush2; brush2 = brush2->next)
            {
                if (brush2 == brush1)
                    continue;
                for (j = 0; j < brush2->def->faceCount; j++)
                {
                    if (FUN_00447a50(PLANE(face1), PLANE(&brush2->def->faces[j]), true))
                        break;
                }
                if (j < brush2->def->faceCount)
                    break;
            }
            if (brush2)
                continue;
            for (brush2 = brush1->next; brush2; brush2 = brush2->next)
            {
                for (j = 0, face2 = brush2->def->faces; j < brush2->def->faceCount; j++, face2++)
                {
                    for (brush3 = brushlist; brush3; brush3 = brush3->next)
                    {
                        if (brush3 == brush2)
                            continue;
                        for (k = 0; k < brush3->def->faceCount; k++)
                        {
                            if (FUN_00447a50(PLANE(face2), PLANE(&brush3->def->faces[k]), true))
                                break;
                        }
                        if (k < brush3->def->faceCount)
                            break;
                    }
                    if (brush3)
                        continue;
                    if (FUN_00447a50(PLANE(face1), PLANE(face2), false))
                    {
                        if (!onlyshape && face1->texdef[DAT_01128d90].radMat != face2->texdef[DAT_01128d90].radMat)
                            return NULL;
                    }
                    else if (FUN_004481e0(face1->w, face2->w, face1->plane.normal, face2->plane.normal, (float)face1->plane.dist, (float)face2->plane.dist))
                        return NULL;
                }
            }
        }
    }
    brushdef_t *newBrushDef = (brushdef_t *)operator new(sizeof(brushdef_t));
    memset(newBrushDef, 0, sizeof(brushdef_t));
    for (brush1 = brushlist; brush1; brush1 = brush1->next)
    {
        for (i = 0; i < brush1->faceCount; i++)
        {
            face1 = &brush1->def->faces[i];
            for (brush2 = brushlist; brush2; brush2 = brush2->next)
            {
                if (brush2 == brush1)
                    continue;
                for (j = 0; j < brush2->def->faceCount; j++)
                {
                    if (FUN_00447a50(PLANE(face1), PLANE(&brush2->def->faces[j]), true))
                        break;
                }
                if (j < brush2->def->faceCount)
                    break;
            }
            if (brush2)
                continue;
            for (n = 0; n < newBrushDef->faceCount; n++)
            {
                face3 = &newBrushDef->faces[n];
                if (FUN_00447a50(PLANE(face1), PLANE(face3), false) || FUN_00447a50(PLANE(face1), PLANE(face3), true))
                    break;
            }
            if (n >= newBrushDef->faceCount)
                Face_Alloc(newBrushDef, face1);
        }
    }
    FUN_004671b0((entity_t *)brushlist->owner->def, newBrushDef);
    assert(newBrushDef->owner == brushlist->owner->def);
    brush_t *newbrush = FUN_00458440(newBrushDef, (entity_t *)brushlist->owner);
    FUN_0045a220(newBrushDef, false);
    return newbrush;
}

// padding for deferred CSG_MakeHollow, Brush_MergeList, CSG_Merge
void Sys_Printf(const char *fmt, ...);
void FUN_004592f0(brush_t *b);
brush_t *FUN_0045fb40(brush_t *brushlist, bool onlyshape);





// Q3 CSG_Merge
void FUN_0045ff30()
{
    brush_t *b, *next, *newlist, *newbrush;
    entity_s_def *owner;

    Sys_Printf("Merging...\n");
    if (selected_brushes.next == &selected_brushes)
    {
        Sys_Printf("No brushes selected.\n");
        return;
    }
    if (selected_brushes.next->next == &selected_brushes)
    {
        Sys_Printf("At least two brushes have to be selected.\n");
        return;
    }
    assert(selected_brushes.next->owner->def == selected_brushes.next->def->owner);
    owner = selected_brushes.next->owner->def;
    for (b = selected_brushes.next; b != &selected_brushes; b = next)
    {
        next = b->next;


        assert(b->owner->def == b->def->owner);
        if (b->owner->def->eclass->fixedsize)
        {
            Sys_Printf("Cannot add fixed size entities.\n");
            return;
        }
        if (b->patch)
        {
            Sys_Printf("Cannot add patches.\n");
            return;
        }
        if (b->owner->def != owner)
        {
            Sys_Printf("Cannot add brushes from different entities.\n");
            return;
        }
    }
    newlist = NULL;
    for (b = selected_brushes.next; b != &selected_brushes; b = next)
    {
        next = b->next;
        FUN_004592f0(b);
        b->next = newlist;
        b->prev = NULL;
        newlist = b;
    }
    newbrush = FUN_0045fb40(newlist, true);
    if (!newbrush)
    {
        for (b = newlist; b; b = next)
        {
            next = b->next;
            b->next = NULL;
            b->prev = NULL;
            FUN_00459210(b, &selected_brushes);
        }
        Sys_Printf("Cannot add a set of brushes with a concave hull.\n");
        return;
    }
    for (b = newlist; b; b = next)
    {
        next = b->next;
        b->next = NULL;
        b->prev = NULL;
        Brush_Free(b);
    }
    FUN_00459210(newbrush, &selected_brushes);
    Sys_Printf("done.\n");
    g_nUpdateBits = -1;
}





















void Brush_GetFaceFlags(brushdef_t *def, int *outAnySurface, int *outAllSurface, int *outAnyCompile, int *outAllCompile)
{
    assert(def);
    assert(!def->patch);
    int anySurface = 0;
    int allSurface = -1;
    int anyCompile = 0;
    int allCompile = -1;

    for (int faceIndex = 0; faceIndex < def->faceCount; faceIndex++)
    {
        assert(def->faces[faceIndex].texdef[g_qeglobals.activeMaterial].radMat);
        radmat_t *radMat = def->faces[faceIndex].texdef[g_qeglobals.activeMaterial].radMat;
        anySurface |= radMat->surfaceFlags;
        allSurface &= radMat->surfaceFlags;
        anyCompile |= radMat->compileFlags;
        allCompile &= radMat->compileFlags;
    }
    if (outAnySurface)
        *outAnySurface = anySurface;
    if (outAllSurface)
        *outAllSurface = allSurface;
    if (outAnyCompile)
        *outAnyCompile = anyCompile;
    if (outAllCompile)
        *outAllCompile = allCompile;
}
// padding for spacing
// padding for spacing
// padding for spacing
// padding for spacing
// padding for spacing
// padding for spacing
bool Brush_IsFixedOrPatch(brushdef_t *def)
{
    assert(def);
    assert(def->owner);
    assert(def->owner->eclass);
    if (def->owner->eclass->fixedsize)
        return true;
    return def->patch ? true : false;
}

char Brush_FaceFlags_Check80(brushdef_t *def)
{
    int allCompile;
    Brush_GetFaceFlags(def, NULL, NULL, NULL, &allCompile);
    char c = allCompile & 0x80;
    return !c;
}

bool Brush_IsFiltered(brushdef_t *def)
{
    int anySurface, allSurface, allCompile;
    Brush_GetFaceFlags(def, &anySurface, &allSurface, NULL, &allCompile);
    if (!(anySurface & 0x20000000))
    {
        if (allSurface & 1)
            return true;
    }
    return false;
}

#include <stdlib.h>
#include <string.h>
extern winding_t *Winding_Clone(const winding_t *w);
extern int FUN_00448550(const winding_t *in, const float normal[3], double dist, float epsilon, winding_t **front, winding_t **back);
struct brushdef_t;
extern void FUN_00459430(brushdef_t *b, face_t *f, radmat_t *mat);
struct qtexture_s;
extern qtexture_s *__fastcall FUN_00440840(char *name);
void Sys_Printf(const char *fmt, ...);
bool FUN_00460470(winding_t *w, const plane_t *plane, brushdef_t *skip, brush_t *node, int faceIndex);

bool FUN_00460440(brushdef_t *skip, brushdef_t *b)
{
    if (b == skip)
        return true;
    if (Brush_IsFixedOrPatch(b))
        return true;
    if (Brush_IsFiltered(b))
        return false;
    return true;
}

bool FUN_00460470(winding_t *w, const plane_t *plane, brushdef_t *skip, brush_t *node, int faceIndex)
{
    if (!w)
        return false;
    for (;;)
    {
        for (;; node = node->next)
        {
            if (node == &selected_brushes)
            {
                free(w);
                return true;
            }
            brushdef_t *b = node->def;
            if (b == skip || Brush_IsFixedOrPatch(b))
                continue;
            int anySurface, allSurface, allCompile;
            Brush_GetFaceFlags(b, &anySurface, &allSurface, NULL, &allCompile);
            if (!(anySurface & 0x20000000) && (allSurface & 1))
                break;
        }
        for (;;)
        {
#line 407
            assert(faceIndex >= 0 && faceIndex < node->def->faceCount);
            face_t *f = &node->def->faces[faceIndex];
            winding_t *front, *back;
            int side = FUN_00448550(w, f->plane.normal, f->plane.dist, 0.01f, &front, &back);
            free(w);
            w = back;
            if (FUN_00460470(front, plane, skip, node->next, 0))
            {
                if (w)
                    free(w);
                return true;
            }
            if (side == 2)
            {
                float d = f->plane.normal[0] * plane->normal[0] + f->plane.normal[1] * plane->normal[1] + f->plane.normal[2] * plane->normal[2];
                if (d > 0.0f)
                    break;
            }
            faceIndex++;
            if (!w)
                return false;
            if (faceIndex == node->def->faceCount)
            {
                free(w);
                return false;
            }
        }
        faceIndex = 0;
        if (!w)
            return false;
        node = node->next;
    }
}

bool FUN_00460650(brushdef_t *b, face_t *face)
{
    if (!face->w)
        return true;
    winding_t *w = Winding_Clone(face->w);
    return !FUN_00460470(w, &face->plane, b, selected_brushes.next, 0);
}
#pragma auto_inline(off) // retail calls it at 0x4607f0
bool FUN_00460690(brushdef_t *b, face_t *face)
{
    if (face->w)
    {
        bool visible = !FUN_00460470(Winding_Clone(face->w), &face->plane, b, selected_brushes.next, 0);
        if (!visible) return false;
    }
    FUN_00459430(b, face, (radmat_t *)FUN_00440840("caulk"));
    return true;
}
#pragma auto_inline(on)


void FUN_00460700()
{
    int count = 0;
    for (brush_t *b = selected_brushes.next; b != &selected_brushes; b = b->next)
    {
        brushdef_t *def = b->def;
        if (Brush_IsFixedOrPatch(def))
            continue;
        if (!Brush_FaceFlags_Check80(def))
            continue;
        for (int faceIndex = 0; faceIndex < def->faceCount; faceIndex++)
        {
            face_t *face = &def->faces[faceIndex];
            assert(face->texdef[g_qeglobals.activeMaterial].radMat);
            radmat_t *radMat = face->texdef[g_qeglobals.activeMaterial].radMat;
            if (radMat->compileFlags & 0x80)
                continue;
            if (!_stricmp(radMat->name, "caulk"))
                continue;
            if (FUN_00460690(def, face))
                count++;
        }
    }
    if (!count)
        Sys_Printf("no faces caulked\n");
    else if (count == 1)
        Sys_Printf("1 face caulked\n");
    else
        Sys_Printf("%i faces caulked\n", count);
    g_nUpdateBits |= 1;
}
