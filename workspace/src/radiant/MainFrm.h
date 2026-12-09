#pragma once

#include "radiant_wnd.h"
#include "TextureBar.h"

class CEditWnd;
class CTexWnd;

class CMainFrame : public CFrameWnd
{
  DECLARE_DYNAMIC(CMainFrame)
  DECLARE_MESSAGE_MAP()
public:
  virtual BOOL PreCreateWindow(CREATESTRUCT &cs);
  virtual BOOL PreTranslateMessage(MSG *pMsg);
  virtual BOOL OnCommand(WPARAM wParam, LPARAM lParam);
  virtual LRESULT DefWindowProc(UINT message, WPARAM wParam, LPARAM lParam);
  virtual LRESULT WindowProc(UINT message, WPARAM wParam, LPARAM lParam);
  virtual ~CMainFrame();
  void RoutineProcessing();
  void UpdateWindows(int nBits);
  afx_msg void OnClose();
  afx_msg void OnTimer(UINT nIDEvent);
  afx_msg void OnKeyDown(UINT nChar, UINT nRepCnt, UINT nFlags);
  afx_msg void OnKeyUp(UINT nChar, UINT nRepCnt, UINT nFlags);
  void HandleKey(UINT nChar, UINT nRepCnt, UINT nFlags, bool bDown = true)
  {
    if (bDown)
      OnKeyDown(nChar, nRepCnt, nFlags);
    else
      OnKeyUp(nChar, nRepCnt, nFlags);
  };
  afx_msg void OnSysKeyDown(UINT nChar, UINT nRepCnt, UINT nFlags);
  afx_msg void OnDestroy();
  afx_msg void OnSizing(UINT nSide, LPRECT pRect);
  afx_msg void OnFileExit();
  CMainFrame();
  afx_msg int OnCreate(LPCREATESTRUCT lpCreateStruct);
  void SetActiveXY(CXYWnd *p);
  CXYWnd *ActiveXY();
  void FUN_004115b0();
  void FUN_0041b590(int id);
  void FUN_0041b820();
  void FUN_00414da0();
  void FUN_00414de0();
  void FUN_00415100();
  void FUN_00415140();
  void FUN_004151e0();
  void FUN_00415650();
  void FUN_00415660();
  void FUN_004156a0();
  void FUN_00414ec0();
  void FUN_00415390();
  void FUN_00415750();
  void FUN_00415a10(UINT nID);
  void FUN_00415b50();
  void FUN_00415c20();
  void FUN_004157f0(float step);
  void FUN_004162c0();
  void FUN_00417970();
  void FUN_00417a30();
  void FUN_00417ae0();
  void FUN_00417b50();
  void FUN_00418d40();
  void FUN_00419260();
  void FUN_004193e0();
  void FUN_0041a3e0();
  void FUN_0041a4d0();
  void FUN_0041b100();
  void FUN_0041b720();
  afx_msg BOOL OnMouseWheel(UINT nFlags, short zDelta, CPoint pt);
  afx_msg void OnSize(UINT nType, int cx, int cy);
  void FUN_004159e0();
  void FUN_00416030();
  void FUN_00416050();
  void FUN_00416070();
  void FUN_00416680();
  void FUN_004168c0();
  void FUN_00416e90();
  void FUN_00416ed0();
  void FUN_00416f10();
  void FUN_00416f50();
  void FUN_00416f90();
  void FUN_00416fd0();
  void FUN_004170b0();
  void FUN_004170c0();
  void FUN_004170e0();
  void FUN_004170f0();
  void FUN_004171b0();
  void FUN_00417400();
  void FUN_00417450();
  void FUN_00417660();
  void FUN_00417840();
  void FUN_00417a90();
  void FUN_00417e40();
  void FUN_00417ea0();
  void FUN_004185d0();
  void FUN_00418820();
  void FUN_00418a70();
  void FUN_00418ec0();
  void FUN_00419000();
  void FUN_00419020();
  void FUN_004196a0();
  void FUN_00419720();
  void FUN_00419860();
  void FUN_00419a60();
  void FUN_00419ab0();
  void FUN_00419b90();
  void FUN_00419d40();
  void FUN_00419da0();
  void FUN_00419e90();
  void FUN_00419fa0();
  void FUN_00419fc0();
  void FUN_00419fd0();
  void FUN_00419ff0();
  void FUN_0041a010(int nDirection, int nAmount);
  void FUN_0041a330();
  void FUN_0041b070();
  void FUN_0041b0b0();
  void FUN_0041b640();
  void FUN_0041b660();
  void FUN_0041b680();
  void FUN_0041b6a0();
  void FUN_0041b6c0();
  void FUN_0041b930();
  void FUN_0041b950();
  void FUN_0041b980();
  void FUN_0041b9b0();
  void FUN_0041b9e0();
  void FUN_0041ba10();
  void FUN_0041ba40();
  void FUN_0041c1d0();
  void OnSplinesMode(); void FUN_0041be80(); void OnSplineTest();
  void FUN_00415210(UINT nID);
  void FUN_00415240();
  void FUN_00415260();
  void FUN_00415270();
  void SetStatusText(int nPane, const char *pText);
  void FUN_00417cf0();
  void FUN_00419560();
  void FUN_00419cc0();
  void FUN_004190a0(CCmdUI *pCmdUI);
  CStatusBar m_wndStatusBar;
  CLstToolBar m_wndToolBar;
  CDialogBar m_wndDialogBar;
  CTextureBar m_wndTextureBar;
  CSplitterWnd m_wndSplit1;
  CSplitterWnd m_wndSplit2;
  CSplitterWnd m_wndSplit3;
  CXYWnd *field_0788;
  CCamWnd *field_078c;
  CCamWnd *GetCamera() { return field_078c; }
  CTexWnd *field_0790;
  CZWnd *field_0794;
  CWnd *field_0798;
  CEditWnd *field_079c;
  int field_07a0;
  CString m_strStatus[15];
  CXYWnd *m_pActiveXY;
  bool field_07e4;
  bool field_07e5;
  bool field_07e6;
  virtual BOOL OnCreateClient(LPCREATESTRUCT lpcs, CCreateContext *pContext);
  // update handlers: the CCmdUI argument is enabled from view state
  void FUN_00417150(CCmdUI *pCmdUI);
  void FUN_004190e0(CCmdUI *pCmdUI);
  void FUN_00419ba0(CCmdUI *pCmdUI);
};
