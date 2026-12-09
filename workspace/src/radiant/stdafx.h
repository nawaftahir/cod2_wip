#pragma once

// MFC header routines omit frames; game routines retain them.
#pragma optimize("y", on)
#include <math.h>
#include <afxwin.h>
#include <afxext.h>
#include <afxcmn.h>
#include <afxdlgs.h>
#pragma optimize("y", off)
#include "../universal/com_math.h"
char *va(const char *format, ...);
int Q_stricmp(const char *s1, const char *s2);
#include "../universal/splines/splines.h"
#include "MainFrm.h"
