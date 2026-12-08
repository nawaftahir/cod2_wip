PINNED 11-25 from retail strings + Mac STABS:
- Windows PDB paths: c:\builds\crc6_v1\pc\cod2\pc\{CoD2MP_s,CoD2SP_s,gfx_d3d_mp_x86_s,gfx_d3d_x86_s}.pdb (1.0); 1.2/1.3 = c:\builds\pc_1.3_1_1\pc\cod2\pc\. libwww at ...\pc\cod2src\libwww\Library\src (1.3 exe). All binaries built from ONE tree.
- Mac demo (Aspyr port, kevin): .../COD2/Project/PC/{game,gfx_d3d,EffectsCore,cgame,qcommon,bgame,universal,xanim,script,client,ui,server,stringed,win32,jpeg-6,zlib,devgui,botlib} + Project/Mac/{DirectX 9,Main,Extras/CoreAudio}.
- Steam Mac MP: /depot/CoD2_MacShip/CoD2/Source/PC/{...,cgame_mp,game_mp,client_mp,server_mp,ui_mp,speex,groupvoice,punkbuster} + Source/libwww + Source/Mac.
- SP and MP share one PC/ tree; MP code lives in *_mp sibling dirs; gfx_d3d is a dir in the same tree (DLL target, not separate repo).
Our cod2engine mp-1.3/src already matches these dir names (extra: compat, oc, unknown, lib).
How to apply: final monorepo = one src/ shaped like PC/ with per-binary target lists, see [[project-client-state-1120]].
