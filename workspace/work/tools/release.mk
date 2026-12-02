# Release link: same objects, retail PDB path and DLL name, pinned timestamp and PDB GUID.
# Run in the build image after a normal build; needs /rel/timepin.so and /rel/guidpin.so mounted.
include $(SRCDIR)/profile.mk
REL := $(B)/release/gfx_d3d_mp_x86_s.dll
PSDK := $(if $(wildcard /psdk),/LIBPATH:Z:\\psdk)
ifeq ($(GFX_VERSION),13)
PDB_DIR := c:\builds\pc_1.3_1_1\pc\cod2\pc
PDB_GUID := 40c225c94516bc42a9dd5275098e63cf
DLL_TIME := 1146528512
LIB_TIME := 1146528505
else
PDB_DIR := c:\builds\crc6_v1\pc\cod2\pc
PDB_GUID := c27429146c5af548b39a25c1649e5e89
DLL_TIME := 1128651481
LIB_TIME := 1128651473
endif
release: $(REL)
$(REL): $(OBJS)
	@mkdir -p $(B)/release "$$(winepath -u '$(PDB_DIR)')"
	wineserver -k 2>/dev/null; export WINESERVER=/usr/lib/wine/wineserver32 TIMEPIN=$(DLL_TIME) TZ=UTC GUIDPIN=$(PDB_GUID) LD_PRELOAD="/rel/timepin.so /rel/guidpin.so"; \
	printf 'LIBRARY gfx_d3d_mp_x86_s.dll\nEXPORTS\n%s\n' $(subst /EXPORT:,,$(ROOTS)) > $(B)/release/gfx.def; \
	TIMEPIN=$(LIB_TIME) $(LINK) /lib /nologo /DEF:$(subst /,\\,$(B))\\release\\gfx.def /MACHINE:X86 /OUT:$(subst /,\\,$(B))\\release\\gfx_d3d_mp_x86_s.lib > $(B)/release/lib.log 2>&1 || { cat $(B)/release/lib.log; exit 1; }; \
	$(LINK) /nologo /DLL /LTCG /DEBUG '/PDB:$(PDB_DIR)\gfx_d3d_mp_x86_s.pdb' /OPT:NOREF /OPT:NOICF /BASE:0x10000000 \
	/MAP:$(subst /,\\,$(B))\\release\\gfx_d3d_mp_x86_s.map $(XL) $(PSDK) /LIBPATH:Z:\\dxsdk\\Lib /LIBPATH:Z:\\dxsdk\\Lib\\x86 \
	/OUT:$(subst /,\\,$(REL)) $(subst /,\\,$(OBJS)) $(subst /,\\,$(B))\\release\\gfx_d3d_mp_x86_s.exp d3d9.lib d3dx9.lib DxErr9.lib ddraw.lib kernel32.lib user32.lib gdi32.lib advapi32.lib uuid.lib > $(B)/release/link.log 2>&1 || { tail -10 $(B)/release/link.log; exit 1; }
