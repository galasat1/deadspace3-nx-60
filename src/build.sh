#!/bin/bash
# build.sh <ds1|ds2|ds3>... : build tang dan sau khi va
export DEVKITPRO=/opt/devkitpro PATH=/opt/devkitpro/tools/bin:$PATH
cd ~/ds_nx; : > td2.txt
for g in "$@"; do
  T=$g; F=$g; [ $g = ds2 ] && T=deadspace2 && F=deadspace2
  E=""; [ $g != ds2 ] && E="-D${g^^}_DEPURACION=OFF"
  echo "[$(date +%T)] BAT DAU $g" >> td2.txt
  if { cmake $E $g-nx/$F/out/sw && cmake --build $g-nx/$F/out/sw -j 5; } > log2_$g.txt 2>&1; then
    n=$(strings $g-nx/$F/out/sw/$T | grep -cE "lsfg-dem|switch/$g-nx/lsfg.ini|config/rung_hd/")
    echo "[$(date +%T)] XONG $g, dau LSFG+rung trong file: $n (phai >= 3)" >> td2.txt; else echo "[$(date +%T)] LOI $g" >> td2.txt; fi
done
echo HET >> td2.txt