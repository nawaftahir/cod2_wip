// draft of 0x45f340 (brush.cpp), 62%: linking it stack-aligns 16 fns (see ledger/defer.tsv)
void VectorRotate(const vec3_t vIn, const vec3_t vRotation, vec3_t out);

// 0x0045f340 (855 B): rotate a brush by a matrix about origin; fixed-size entities turn their angles key
void FUN_0045f340(brush_t *b, float *matrix, bool bSnap, int axis, float angle, bool flip, float *origin)
{
    const vec3_t *m = (const vec3_t *)matrix;
    int i, j, k;
    if (b->patch)
    {
#line 4268
        assert(b->def->patch == b->patch->def);
        FUN_0042eaf0(b->def->patch, origin, matrix, bSnap);
        return;
    }
    bool lock[2];
    lock[0] = dword_01233b64->field_244 != 0;
    lock[1] = dword_01233b64->field_1bc != 0;
#line 4277
    assert(b->owner->def == b->def->owner);
    entity_t *e = (entity_t *)b->owner->def;
    if (e->eclass->fixedsize)
    {
        if (angle == 0.0f)
            return;
        vec3_t angles, delta;
        delta[0] = e->origin[0] - origin[0];
        angles[0] = angles[1] = angles[2] = 0;
        angles[axis] = angle;
        delta[1] = e->origin[1] - origin[1];
        delta[2] = e->origin[2] - origin[2];
        if (VectorLengthSquared(delta) != 0.0f)
        {
            vec3_t rotated;
            VectorRotate(delta, angles, rotated);
            VectorSubtract(rotated, delta, delta);
            FUN_0045e1a0(b->def, delta, true);
        }
        vec3_t axis1[3], axis2[3];
        FUN_00467640(e, angles);
        AnglesToAxis(angles, axis1);
        for (i = 0; i < 3; i++)
            Vec3Rotate(axis1[i], m, axis2[i]);
        AxisToAngles(axis2, angles);
        FUN_00465bf0(e, "angles", va("%g %g %g", angles[0], angles[1], angles[2]));
        FUN_0045a220(b->def, true);
    }
    else
    {
        face_t *f = b->def->faces;
        for (i = 0; i < b->faceCount; i++, f++)
        {
            if (flip)
            {
                vec3_t temp;
                VectorCopy(f->planepts[0], temp);
                VectorCopy(f->planepts[2], f->planepts[0]);
                VectorCopy(temp, f->planepts[2]);
            }
            float st[2][3][2];
            FUN_00454b70(st, f);
            for (j = 0; j < 3; j++)
            {
                vec3_t d;
                VectorSubtract(f->planepts[j], origin, d);
                for (k = 0; k < 3; k++)
                    f->planepts[j][k] = origin[k] + d[0] * m[k][0] + m[k][2] * d[2] + m[k][1] * d[1];
            }
            FUN_00454c80(f, st, lock);
        }
        FUN_0045a220(b->def, bSnap);
    }
    if (DAT_011298b0 == 1 || DAT_011298b0 == 2)
        SetupVertexSelection();
    Sys_MarkMapModified();
    b->def->version++;
}

