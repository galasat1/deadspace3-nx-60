#!/usr/bin/env python3
"""va_pgo_ds.py ds1|ds2|ds3 [--tra] : them PGO vao CMakeLists cua Dead Space (cache DS_PGO = "" | generate | use). Theo cach SH3 (kb 26 muc L, AG).
generate: so dem ra sdmc:/config/lay_mau/pgo/pgo_N.stream moi NX_PGO_GIAY giay (nx_pgo_ghi.c + nx_pgo_tu_bat.c, khong sua main). use: doc ~/ds_nx/pgo/<game>/*.gcda"""
import os, sys, shutil
g = sys.argv[1]; T = {'ds1': 'ds1', 'ds2': 'deadspace2', 'ds3': 'ds3'}[g]; p = os.path.expanduser('~/ds_nx/%s-nx/%s/CMakeLists.txt' % (g, T)); bk = p + '.goc_pgo'
if '--tra' in sys.argv: shutil.copyfile(bk, p); os.utime(p); sys.exit('da tra')
t = open(p).read()
if 'DS_PGO' in t: sys.exit('da va san')
if not os.path.exists(bk): shutil.copyfile(p, bk)
open(p, 'w').write(t.rstrip('\n') + '''

# ---- Me 26/12/2026: PGO (tools/lsfg/ports/ds/va_pgo_ds.py). DS_PGO = "" | generate | use
set(DS_PGO "" CACHE STRING "PGO: empty, generate or use")
set(DS_PGO_DIR "$ENV{HOME}/ds_nx/pgo/@G@" CACHE PATH "Folder of the .gcda files")
if(DS_PGO STREQUAL "generate")
  set(_pgo "-fprofile-generate=${DS_PGO_DIR}" "-fprofile-prefix-path=${CMAKE_BINARY_DIR}" -fno-profile-values -fprofile-update=single -fprofile-info-section=gcov_info)
  enable_language(C)
  add_library(ds_pgo_ghi OBJECT /mnt/c/port/tools/mau_ma_switch/nx_pgo_ghi.c /mnt/c/port/tools/mau_ma_switch/nx_pgo_tu_bat.c /mnt/c/port/tools/mau_ma_switch/nx_thoat_em.c)
  target_include_directories(ds_pgo_ghi PRIVATE /opt/devkitpro/libnx/include)
  target_compile_definitions(ds_pgo_ghi PRIVATE NX_PGO_GIAY=45)
  target_sources(@T@ PRIVATE $<TARGET_OBJECTS:ds_pgo_ghi>)
elseif(DS_PGO STREQUAL "use")
  set(_pgo "-fprofile-use=${DS_PGO_DIR}" "-fprofile-prefix-path=${CMAKE_BINARY_DIR}" -fprofile-correction -fno-profile-values -fprofile-partial-training -Wno-missing-profile -Wno-coverage-mismatch --param=max-inline-insns-auto=64 --param=inline-unit-growth=12)
endif()
if(DS_PGO)
  target_compile_options(@T@ PRIVATE ${_pgo})
  target_compile_options(@T@_recomp PRIVATE ${_pgo}) # code game nam o target rieng: thieu dong nay la PGO vo tac dung
@M@  target_link_options(@T@ PRIVATE ${_pgo})
@R@endif()
'''.replace('@M@', '' if g != 'ds3' else '''  target_compile_options(ds3_deadspace_game_f PRIVATE ${_pgo}) # DS3: game that nam trong module nay, khong phai ds3_recomp
''').replace('@R@', {'ds1': '', 'ds3': '''  set_source_files_properties("${DS3_TREE}/ds3_register.cpp" "${DS3_GAME_TREE}/ds3_register.cpp" PROPERTIES SKIP_PRECOMPILE_HEADERS ON COMPILE_OPTIONS "${REXGLUE_RECOMP_OPTIONS};-O1;-fno-profile-arcs;-fno-profile-generate;-fno-profile-use")
'''}[g] if g != 'ds2' else '''  # file dang ky ham (47.739 dong SetFunction, chay 1 lan): -O3 + bo dem mat hon 17 phut
  set_source_files_properties("${CMAKE_BINARY_DIR}/src_tu2_nx/ds2_rex_diagnostic_register.cpp" PROPERTIES SKIP_PRECOMPILE_HEADERS ON COMPILE_OPTIONS "-O1;-fno-profile-arcs;-fno-profile-generate;-fno-profile-use")
''').replace('@G@', g).replace('@T@', T)); print('DA VA', p)
