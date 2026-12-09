#pragma once

/* CFilterSettings is the retail class name (RTTI); only the members written here are declared. */
class CFilterSettings : public CDialog
{
public:
  CString m_text470; // offset 0x70, bound to edit 0x470
  CFilterSettings(CWnd *pParent);
  virtual void DoDataExchange(CDataExchange *pDX);
  virtual BOOL OnInitDialog();
  afx_msg void OnShowWindow(BOOL bShow, UINT nStatus);
  virtual void OnOK();
  void FUN_0040e4f0();
  void FUN_0040e660();
  virtual BOOL OnCommand(WPARAM wParam, LPARAM lParam);
  void FUN_0040e780();
  void FUN_0040e7f0();
  void FUN_0040e860();
  void FUN_0040e8d0();
  void FUN_0040e940();
  void FUN_0040e9b0();
  void FUN_0040ea20();
  void FUN_0040ea90();
  void FUN_0040eb00();
  void FUN_0040eb70();
  void FUN_0040ebe0();
  void FUN_0040ec50();
  void FUN_0040ecc0();
  void FUN_0040ed30();
  void FUN_0040eda0();
  void FUN_0040ee10();
  void FUN_0040ee80();
  void FUN_0040eef0();
  void FUN_0040ef60();
  void FUN_0040efd0();
  void FUN_0040f040();
  void FUN_0040f0b0();
  void FUN_0040f120();
  void FUN_0040f190();
  void FUN_0040f200();
  void FUN_0040f270();
  void FUN_0040f2e0();
  void FUN_0040f350();
  void FUN_0040f3c0();
  void FUN_0040f430();
  void FUN_0040f4a0();
  void FUN_0040f510();
  void FUN_0040f580();
  void FUN_0040f5f0();
  void FUN_0040f660();
  void FUN_0040f6d0();
  void FUN_0040f740();
  void FUN_0040f7b0();
  void FUN_0040f820();
  void FUN_0040f890();
  void FUN_0040f900();
  void FUN_0040f970();
  void FUN_0040f9e0();
  DECLARE_MESSAGE_MAP()
};
