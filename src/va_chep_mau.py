# -*- coding: utf-8 -*-
"""va_chep_mau.py ds1|ds2|ds3 [--tra] : CopySamplesOut cua bo giai ma tieng bang NEON (mau_ma_switch/eaxma_chep_mau.h).
512 lan goi dau: chay ca ma goc roi so tung byte; lech mot lan la tu quay ve ma goc va ghi log "[audio] chep mau"."""
import os, sys, shutil
g = sys.argv[1]
T, F, r = {'ds1': ('ds1', 'sub_826A3D18', 4), 'ds2': ('deadspace2', 'rw__audio__core__EaXmaDec__CopySamplesOut', 3), 'ds3': ('ds3', 'sub_886AAB68', 3)}[g]
p = os.path.expanduser('~/ds_nx/%s-nx/%s/src/%s_audio.cpp' % (g, T, g)); b = p + '.goc_chep'
if '--tra' in sys.argv:
    if os.path.exists(b): shutil.copyfile(b, p); os.remove(b); print('da tra')
    sys.exit()
s = open(p, encoding='utf-8').read()
if 'EaXmaChepMau' in s: sys.exit('da va san')
shutil.copyfile(p, b)
open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip('\n') + '''

// ---- Me 26/12/2026 (tools/lsfg/ports/ds/va_chep_mau.py): the XMA decoder's CopySamplesOut (big-endian 16-bit PCM to float,
// stereo split) on NEON. The first 512 calls run the game's own code too and compare every byte.
#include "/mnt/c/port/tools/mau_ma_switch/eaxma_chep_mau.h"
#include <vector>
REX_EXTERN(__imp__@F@);
REX_EXTERN(@F@) {
  static std::atomic<uint32_t> lan{0};
  static std::atomic<bool> hong{false};
  if (hong.load(std::memory_order_relaxed)) { __imp__@F@(ctx, base); return; }
  uint8_t* const trai = REX_RAW_ADDR(ctx.r@0@.u32);
  uint8_t* const phai = REX_RAW_ADDR(ctx.r@1@.u32);
  const uint8_t* const goc = REX_RAW_ADDR(ctx.r@2@.u32);
  const uint32_t lech = ctx.r@3@.u32;
  const int32_t kenh = ctx.r@4@.s32, n1 = ctx.r@5@.s32, n2 = ctx.r@6@.s32;
  if (lan.load(std::memory_order_relaxed) < 512) {
    const size_t co = size_t(n1 > 0 ? n1 : 0) * 4 + size_t(n2 > 0 ? n2 : 0) * 4;
    std::vector<uint8_t> a, b;
    __imp__@F@(ctx, base);
    a.assign(trai, trai + co);
    if (kenh != 1) b.assign(phai, phai + co);
    EaXmaChepMau(trai, phai, goc, lech, kenh, n1, n2);
    const bool khac = std::memcmp(a.data(), trai, co) != 0 || (kenh != 1 && std::memcmp(b.data(), phai, co) != 0);
    if (khac) {
      hong = true;
      std::memcpy(trai, a.data(), co);
      if (kenh != 1) std::memcpy(phai, b.data(), co);
      REXLOG_ERROR("[audio] chep mau NEON LECH (kenh {} n {} {} lech {}): dung ma goc", kenh, n1, n2, lech);
    } else if (lan.fetch_add(1) + 1 == 512) {
      REXLOG_INFO("[audio] chep mau NEON: 512 lan so deu khop");
    }
    return;
  }
  EaXmaChepMau(trai, phai, goc, lech, kenh, n1, n2);
}
'''.replace('@F@', F).replace('@0@', str(r)).replace('@1@', str(r+1)).replace('@2@', str(r+2)).replace('@3@', str(r+3)).replace('@4@', str(r+4)).replace('@5@', str(r+5)).replace('@6@', str(r+6)))
print('DA VA', g)
