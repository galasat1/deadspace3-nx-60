#!/bin/bash
# gop_pgo_ds.sh ds1|ds2 file.stream... : gop so dem -> ~/ds_nx/pgo/<g>/*.gcda (ban DS_PGO=use doc). Lam lai tu dau moi lan
set -e; g=$1; shift; O=~/ds_nx/pgo/$g; T=/opt/devkitpro/devkitA64/bin/aarch64-none-elf-gcov-tool
rm -rf $O; mkdir -p $O; for f in "$@"; do echo "gop $f $(stat -c %s "$f")"; $T merge-stream "$f"; done
c=$(find $O -name '*.gcda' | wc -l); echo "gcda $c, recomp $(find $O -name '*recomp*.gcda' -o -name '*diagnostic_unit*.gcda' | wc -l)"
python3 ~/hoc/SHH-NX-PORT/tools/pgo_summary.py $O $# 2>&1 | tail -n 5 || true; ls $O | head -3; echo GOP_XONG
