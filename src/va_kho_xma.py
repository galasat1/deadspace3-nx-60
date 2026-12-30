# -*- coding: utf-8 -*-
"""va_kho_xma.py ds1|ds2|ds3 [--tra] : giam tai giai ma tieng XMA (khong doi tieng).
1) kho khung da giai ma (mau_ma_switch/xma_kho_khung.h), 2) chi mo codec khi that su phai giai, 3) doi PCM bang NEON.
Log moi 10 s: "[xma-kho]". lech phai = 0."""
import os, sys, shutil
S = os.path.expanduser('~/ds_nx/%s-nx/sdk/' % sys.argv[1]); DUOI = '.goc_kho'
H, C, D = S + 'include/rex/audio/xma/context.h', S + 'src/audio/xma_context.cpp', S + 'src/audio/xma_decoder.cpp'
if '--tra' in sys.argv:
    for p in (H, C, D):
        if os.path.exists(p + DUOI): shutil.copyfile(p + DUOI, p); os.remove(p + DUOI); print('tra', p)
    sys.exit()
T = {p: open(p, encoding='utf-8').read() for p in (H, C, D)}
if 'GiaiKhung' in T[C]: sys.exit('da va san')
def d(p, a, b):
    assert T[p].count(a) == 1, (p, T[p].count(a), a[:90]); T[p] = T[p].replace(a, b)
d(H, '  int PrepareDecoder(int sample_rate, bool is_two_channel);\n', '''  int PrepareDecoder(int sample_rate, bool is_two_channel);
  // Me 26/12/2026 (va_kho_xma.py): kho khung da giai ma + mo codec muon
  bool MoCodec();
  bool GiaiKhung(int chuan_bi, bool stereo);
  int nhip_ = 0, kenh_ = 0;            // dinh dang dang dung (0: am moi, codec phai mo lai)
  bool can_mo_ = false, loi_mo_ = false;
  uint8_t biet_truoc_ = 0;             // 0 khong biet, 1 codec moi, 2 co goi truoc
  bool codec_tut_ = false;             // kho da tra loi khung truoc, codec chua thay no
  uint32_t co_truoc_ = 0;
  uint64_t bam_truoc_ = 0;
  std::array<uint8_t, 1 + 4096 + 64> goi_truoc_;
''')
d(C, '#include <rex/filesystem.h>\n', '#include <rex/filesystem.h>\n#include "/mnt/c/port/tools/mau_ma_switch/xma_kho_khung.h"\n#if defined(__aarch64__)\n#include <arm_neon.h>\n#endif\n')
d(C, '''  if (av_context_) {
    av_context_->sample_rate = 0;
    av_context_->channels = 0;
  }
  raw_frame_.fill(0);
''', '''  nhip_ = kenh_ = 0;
  biet_truoc_ = 0;
  codec_tut_ = false;
  raw_frame_.fill(0);
''')
i = T[C].index('  if (av_context_->sample_rate != sample_rate ||\n'); j = T[C].index('void XmaContext::PreparePacket(', i)
T[C] = T[C][:i] + '''  if (nhip_ != sample_rate || kenh_ != static_cast<int>(channels)) {
    nhip_ = sample_rate;
    kenh_ = static_cast<int>(channels);
    can_mo_ = true;  // mo that o MoCodec, khi co khung kho khong tra loi duoc
    return 1;
  }
  return 0;
}

bool XmaContext::MoCodec() {
  if (!can_mo_) return av_context_ != nullptr;
  avcodec_free_context(&av_context_);
  av_context_ = avcodec_alloc_context3(av_codec_);
  if (!av_context_) return false;
  av_context_->sample_rate = nhip_;
  av_context_->channels = kenh_;
  av_context_->flags2 |= AV_CODEC_FLAG2_SKIP_MANUAL;
  if (avcodec_open2(av_context_, av_codec_, NULL) < 0) {
    REXAPU_ERROR("XmaContext: Failed to reopen FFmpeg context");
    return false;
  }
  can_mo_ = false;
  xma_kho::K().mo.fetch_add(1, std::memory_order_relaxed);
  return true;
}

// Khung trong av_packet_ -> raw_frame_: lay tu kho neu kho da co dung (dinh dang, goi truoc, goi nay), khong thi giai that.
bool XmaContext::GiaiKhung(int chuan_bi, bool stereo) {
  if (chuan_bi == 1) { biet_truoc_ = 1; codec_tut_ = false; }
  uint8_t* const goi = av_packet_->data;
  const uint32_t co = uint32_t(av_packet_->size), pcm = uint32_t(kBytesPerFrameChannel) << uint32_t(stereo);
  const uint64_t dang = uint64_t(uint32_t(nhip_)) << 1 | uint64_t(stereo);
  const bool co_khoa = biet_truoc_ != 0 && co + 64 <= goi_truoc_.size();
  const uint32_t nt = biet_truoc_ == 2 ? co_truoc_ : 0;
  const uint64_t bam = co_khoa ? xma_kho::Bam(dang, goi, co) : 0, khoa = xma_kho::Khoa(nt ? bam_truoc_ : 0, bam);
  auto giu = [&] {
    std::memcpy(goi_truoc_.data(), goi, co);
    std::memset(goi_truoc_.data() + co, 0, 64);
    co_truoc_ = co; bam_truoc_ = bam; biet_truoc_ = 2;
  };
  xma_kho::Kho& k = xma_kho::K();
  bool trung = false, kiem = false;
  std::array<uint8_t, kBytesPerFrameChannel * 2> mau;
  if (co_khoa) {
    std::lock_guard<std::mutex> g(k.m);
    if (xma_kho::Nut* n = xma_kho::Tim(k, khoa, dang, goi_truoc_.data(), nt, goi, co, pcm)) {
      trung = true;
      n->dung = 1;
      kiem = (++k.trung & 63) == 0;  // 1/64 khung trung: van giai that de so
      std::memcpy(kiem ? mau.data() : raw_frame_.data(), n->d.get() + nt + co, pcm);
    }
  }
  if (trung && !kiem) {
    giu();
    codec_tut_ = true;
    return true;
  }
  bool bu = false, ok = MoCodec();
  loi_mo_ = !ok;
  if (ok && codec_tut_) {  // codec chua thay khung kho vua tra loi: giai bu dung khung do, bo ket qua
    av_packet_->data = goi_truoc_.data();
    av_packet_->size = int(co_truoc_);
    ok = DecodePacket(av_context_, av_packet_, av_frame_);
    av_packet_->data = goi;
    av_packet_->size = int(co);
    codec_tut_ = false;
    bu = true;
  }
  const bool sach = ok;
  ok = !loi_mo_ && DecodePacket(av_context_, av_packet_, av_frame_);
  if (ok) ConvertFrame(reinterpret_cast<const uint8_t**>(&av_frame_->data), stereo, raw_frame_.data());
  {
    std::lock_guard<std::mutex> g(k.m);
    ++k.giai;
    if (bu) ++k.bu;
    if (kiem && ok) { ++k.kiem; if (std::memcmp(mau.data(), raw_frame_.data(), pcm)) ++k.lech; }
    if (ok && sach && co_khoa && !trung) xma_kho::Them(k, khoa, dang, goi_truoc_.data(), nt, goi, co, raw_frame_.data(), pcm);
  }
  if (ok && sach && co + 64 <= goi_truoc_.size()) giu(); else biet_truoc_ = 0;
  return ok;
}

''' + T[C][j:]
d(C, '''  if (PrepareDecoder(data->sample_rate, bool(data->is_stereo)) < 0) {
    data->error_status = 4;
    return;
  }
''', '''  const int chuan_bi = PrepareDecoder(data->sample_rate, bool(data->is_stereo));
''')
d(C, '  const bool decoded = DecodePacket(av_context_, av_packet_, av_frame_);\n', '''  const bool decoded = GiaiKhung(chuan_bi, bool(data->is_stereo));
  if (loi_mo_) {
    loi_mo_ = false;
    data->error_status = 4;
    return;
  }
''')
i = T[C].index('  if (decoded) {\n    ConvertFrame('); j = T[C].index(';\n', i) + 2
T[C] = T[C][:i] + '  if (decoded) {\n' + T[C][j:]
i = T[C].index('void XmaContext::ConvertFrame('); j = T[C].index('#else\n', i)
T[C] = T[C][:j] + '''#elif defined(__aarch64__)
  // Nhu vong duoi (kep [-1,1], nhan 32767, cat phan le, big-endian), 8 mau mot lan
  static_assert(kSamplesPerFrame % 8 == 0);
  const float32x4_t tren = vdupq_n_f32(1.0f), nho = vdupq_n_f32(-1.0f);
  auto tam = [&](const float* p) {
    auto mot = [&](const float* q) { return vmovn_s32(vcvtq_s32_f32(vmulq_n_f32(vminq_f32(vmaxq_f32(vld1q_f32(q), nho), tren), scale))); };
    return vreinterpretq_s16_u8(vrev16q_u8(vreinterpretq_u8_s16(vcombine_s16(mot(p), mot(p + 4)))));
  };
  const auto trai = reinterpret_cast<const float*>(samples[0]);
  if (is_two_channel) {
    const auto phai = reinterpret_cast<const float*>(samples[1]);
    for (uint32_t i = 0; i < kSamplesPerFrame; i += 8) vst2q_s16(out + i * 2, int16x8x2_t{{tam(trai + i), tam(phai + i)}});
  } else {
    for (uint32_t i = 0; i < kSamplesPerFrame; i += 8) vst1q_s16(out + i, tam(trai + i));
  }
''' + T[C][j:]
i = T[D].index('#include <rex/audio/xma/context.h>\n'); T[D] = T[D][:i] + '#include "/mnt/c/port/tools/mau_ma_switch/xma_kho_khung.h"\n' + T[D][i:]
d(D, '  REXLOG_INFO("[xma] reparto (modo {})', '''  {
    xma_kho::Kho& k = xma_kho::K();
    std::lock_guard<std::mutex> g(k.m);
    REXLOG_INFO("[xma-kho] trung {} / giai {} (bu {}), mo codec {}, duoi {}, {:.1f} MB; kiem {} lech {}", k.trung, k.giai, k.bu,
                k.mo.load(), k.duoi, double(k.byte) / 1048576.0, k.kiem, k.lech);
  }
  REXLOG_INFO("[xma] reparto (modo {})''')
for p, s in T.items():
    shutil.copyfile(p, p + DUOI); open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('DA VA', sys.argv[1])
