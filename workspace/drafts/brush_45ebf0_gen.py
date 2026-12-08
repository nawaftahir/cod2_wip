import sys
v=sys.argv[1]
P='workspace/src/radiant/brush.cpp'; s=open(P,newline='',encoding='latin-1').read(); n='\r\n' if '\r\n' in s[:500] else '\n'; s=s.replace(n,'\n')
i=s.index('void FUN_0045ebf0(face_t *face, float nHeight, float nWidth, bool useSelection)\n{'); j=s.index('\n}\n',i)
ang='    FastSinCos(td->rotate * (float)0.017453292f, &sinv, &cosv);\n'
ang='    ang = td->rotate * 0.017453292f;\n    FastSinCos((float)ang, &sinv, &cosv);\n' if v in 'bd' else '    FastSinCos((float)(td->rotate * 0.017453292f), &sinv, &cosv);\n'
dead='    width = max_s - min_s;\n    height = max_t - min_t;\n' if v in 'abefpqrstuvwx' else ''
A='    min_s = DotProduct(mins, vecs[0]);\n    min_t = DotProduct(mins, vecs[1]);\n    max_s = DotProduct(maxs, vecs[0]);\n    max_t = DotProduct(maxs, vecs[1]);\n'
if v=='e': A=A.replace('(mins, vecs[1])','(vecs[1], mins)').replace('(maxs, vecs[1])','(vecs[1], maxs)')
st='        s = cosv * coords[i][0] - sinv * coords[i][1];\n        t = sinv * coords[i][0] + cosv * coords[i][1];\n'
if v=='f': st='        s = cosv * coords[i][0] - sinv * coords[i][1];\n        t = cosv * coords[i][1] + sinv * coords[i][0];\n'
t='''void FUN_0045ebf0(face_t *face, float nHeight, float nWidth, bool useSelection)
{
    winding_t *w;
    vec3_t mins, maxs;
    int i;
    float width, height;
    float rot_width, rot_height;
    float cosv, sinv%s;
    float min_t, min_s, max_t, max_s;
    float s, t;
    vec3_t vecs[2];
    float coords[4][2];
    texdef_t *td;

    if (nHeight < 1.0f)
        nHeight = 1.0f;
    if (nWidth < 1.0f)
        nWidth = 1.0f;
    ClearBounds(mins, maxs);
    if (useSelection)
        FUN_00470ab0(mins, maxs);
    else
    {
        w = face->w;
        if (!w)
            return;
        for (i = 0; i < w->pointCount; i++)
            AddPointToBounds(w->points[i], mins, maxs);
    }
    td = &face->texdef[DAT_01128d94];
'''%(', ang' if v in 'bd' else '')+ang+'''    TextureAxisFromPlane(face->plane.normal, vecs[0], vecs[1]);
'''+A+dead+'''    coords[0][0] = min_s;
    coords[0][1] = min_t;
    coords[1][0] = max_s;
    coords[1][1] = min_t;
    coords[2][0] = min_s;
    coords[2][1] = max_t;
    coords[3][0] = max_s;
    coords[3][1] = max_t;
    min_s = min_t = 131072.0f;
    max_s = max_t = -131072.0f;
    for (i = 0; i < 4; i++)
    {
'''+st+'''        if (i & 1)
        {
            if (s > max_s)
                max_s = s;
        }
        else if (s < min_s)
            min_s = s;
        if (i < 2)
        {
            if (t < min_t)
                min_t = t;
        }
        else if (t > max_t)
            max_t = t;
    }
    rot_width = max_s - min_s;
    rot_height = max_t - min_t;
    if (rot_width == 0.0f || rot_height == 0.0f)
    {
        Sys_Printf("Cannot fit texture - scale would be 0\\n");
        return;
    }
    td->scale[0] = (float)-(rot_width / nWidth);
    td->scale[1] = -(rot_height / nHeight);
    float ws = nWidth * td->scale[0];
    td->shift[0] = min_s - (float)floor(min_s / ws) * ws;
    float hs = nHeight * td->scale[1];
    td->shift[1] = min_t - (float)floor(min_t / hs) * hs;'''
S0='    td->scale[0] = (float)-(rot_width / nWidth);\n    td->scale[1] = -(rot_height / nHeight);\n'
assert S0 in t
if v in 'pu': t=t.replace(S0,'    td->scale[0] = (float)-(rot_width / nWidth);\n    td->scale[1] = (float)-(rot_height / nHeight);\n')
if v in 'qw': t=t.replace(S0,'    td->scale[0] = -(rot_width / nWidth);\n    td->scale[1] = (float)-(rot_height / nHeight);\n')
if v=='r': t=t.replace(S0,'    td->scale[0] = -(float)(rot_width / nWidth);\n    td->scale[1] = -(float)(rot_height / nHeight);\n')
if v=='s': t=t.replace(S0,'    td->scale[0] = -rot_width / nWidth;\n    td->scale[1] = -rot_height / nHeight;\n')
if v in 't': t=t.replace('    vec3_t vecs[2];\n','    float vecs[2][3];\n').replace('vecs[0], vecs[1]);\n    min_s','&vecs[0][0], &vecs[1][0]);\n    min_s')
if v=='u': t=t.replace(A,''.join(A.splitlines(1)[k] for k in (0,2,1,3)))
if v=='w': t=t.replace('    vec3_t vecs[2];\n    float coords[4][2];\n','    float coords[4][2];\n    vec3_t vecs[2];\n')
if v=='x': t=t.replace('vecs[0], vecs[1]);\n    min_s','vecs[0], vecs[1]);\n    width = height = 0;\n    min_s')
if not dead: t=t.replace('    float width, height;\n','')
s=(s[:i]+t+s[j:]).replace('\n',n); open(P,'w',newline='',encoding='latin-1').write(s)
