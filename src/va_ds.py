# va_ds.py <ds1|ds2|ds3|tat_ca>: ghep LSFG x2 (lsfg_switch, deko3d) + nhip + Status Monitor + HD rumble vao cay ~/ds_nx (Me 25/12/2026).
# LSFG chi chay khi co lsfg.ini enabled=1; khong co thi giu dung duong di cu (chuoi anh nen, interval 0). Chay lai nhieu lan van an toan.
import os, sys, re
H = os.path.expanduser('~/ds_nx/')
LSW = '/mnt/c/port/tools/lsfg/lsfg_switch'; RUNG = '/mnt/c/port/tools/mau_ma_switch/rung_hd'
def va(p, ds):
    t = open(p, encoding='utf-8').read(); g = t
    for cu, moi in ds:
        if moi in t: continue
        assert t.count(cu) == 1, (p, t.count(cu), cu[:90])
        t = t.replace(cu, moi)
    if t != g:
        if not os.path.exists(p + '.goc'): open(p + '.goc', 'w', encoding='utf-8').write(g)
        open(p, 'w', encoding='utf-8').write(t); print('  sua', p[len(H):])

# tra ve ban goc truoc khi va (de doi ban va khong chong nhau)
def goc(g):
    import subprocess
    for f in subprocess.run(['find', f'{H}{g}-nx/sdk/src/ui', f'{H}{g}-nx/sdk/include/rex/ui', f'{H}{g}-nx', '-maxdepth', '3', '-name', '*.goc'], capture_output=True, text=True).stdout.split():
        if os.path.exists(f): open(f[:-4], 'w', encoding='utf-8').write(open(f, encoding='utf-8').read()); os.remove(f)
NUCLEO_H = [
('''  DkDevice dispositivo_ = nullptr;
  DkQueue cola_ = nullptr;
  std::mutex candado_;
  std::mutex creaciones_;
};''', '''  DkDevice dispositivo_ = nullptr;
  DkQueue cola_ = nullptr;
  std::mutex candado_;
  std::mutex creaciones_;

 public:
  std::mutex& CandadoCreaciones() { return creaciones_; }  // LSFG (Me): tao khoi nho ben ngoai Dispositivo
};'''),
('''  void Crear(Dispositivo& disp, uint32_t ancho, uint32_t alto, uint32_t intervalo, NWindow* ventana = nullptr);''',
 '''  void Crear(Dispositivo& disp, uint32_t ancho, uint32_t alto, uint32_t intervalo, NWindow* ventana = nullptr,
             bool lsfg = false);'''),
]
NUCLEO = [
('''  qm.flags = DkQueueFlags_Graphics | DkQueueFlags_MediumPrio |
             (zcull ? DkQueueFlags_EnableZcull : DkQueueFlags_DisableZcull);
''', '''  qm.flags = DkQueueFlags_Graphics | DkQueueFlags_MediumPrio |
             (zcull ? DkQueueFlags_EnableZcull : DkQueueFlags_DisableZcull);
#if defined(DS_LSFG)
  if (LsfgBat()) {  // chuoi compute cua LSFG
    qm.flags |= DkQueueFlags_Compute;
    qm.perWarpScratchMemorySize = 64u << 10;
    qm.maxConcurrentComputeJobs = 512;
  }
#endif
'''),
('''void Dispositivo::Crear(bool zcull) {
''', '''#if defined(DS_LSFG)
// lsfg.ini cua rieng port, khong co thi cua chung. Doc mot lan, truoc khi tao hang doi.
bool LsfgBat() {
  static const bool bat = [] {
    lsw_set_log([](int, const char* m) { Registro("%s", m); });
    lsw_set_port_folder(DS_LSFG_PORT);
    if (lsw_load_config(DS_LSFG_PORT "/lsfg.ini") != 0) lsw_load_config(nullptr);
    Registro("[lsfg-ds] %s", lsw_config()->enabled ? "BAT trong ini" : "tat (khong co ini hoac enabled = 0)");
    return lsw_config()->enabled;
  }();
  return bat;
}
#endif

void Dispositivo::Crear(bool zcull) {
'''),
('''void Presentacion::Crear(Dispositivo& disp, uint32_t ancho, uint32_t alto, uint32_t intervalo, NWindow* ventana) {''',
 '''void Presentacion::Crear(Dispositivo& disp, uint32_t ancho, uint32_t alto, uint32_t intervalo, NWindow* ventana,
                         bool lsfg) {'''),
('''  lm.flags = DkImageFlags_UsageRender | DkImageFlags_UsagePresent | DkImageFlags_HwCompression;
''', '''  // LSFG blit thang vao anh man hinh: khong duoc nen (blit vao anh nen co the treo GPU)
  lm.flags = DkImageFlags_UsageRender | DkImageFlags_UsagePresent |
             (lsfg ? uint32_t(DkImageFlags_Usage2DEngine) : uint32_t(DkImageFlags_HwCompression));
'''),
]
PRES = [
('''#include <switch.h>

#include <algorithm>
''', '''#include <switch.h>

#if defined(DS_LSFG)
#include <lsfg_switch.h>
#include <atomic>
#include <condition_variable>
#include <exception>
// Tong khung LSFG da hien: switch_saltynx.cpp (weak) doc de Status Monitor hien "that/hien thi"
static std::atomic<uint64_t> g_lsfg_da_hien{0};
extern "C" unsigned long long lsw_extra_presented(void) { return g_lsfg_da_hien.load(std::memory_order_relaxed); }
#endif

#include <algorithm>
'''),
('''namespace rex::deko3d {
namespace {

using rex::ui::Presenter;
''', '''namespace rex::deko3d {
#if defined(DS_LSFG)
bool LsfgBat();  // nucleo.cpp
#endif
namespace {

using rex::ui::Presenter;
'''),
('''  void DisconnectPaintingFromSurfaceFromUIThreadImpl() override { cadena_.Destruir(); }
''', '''  void DisconnectPaintingFromSurfaceFromUIThreadImpl() override {
#if defined(DS_LSFG)
    LsfgCho();
#endif
    cadena_.Destruir();
  }
'''),
('''    cadena_.Destruir();
    ventana_ = ventana;
''', '''#if defined(DS_LSFG)
    LsfgCho();
#endif
    cadena_.Destruir();
    ventana_ = ventana;
'''),
('''    cadena_.Destruir();
    proveedor_.dispositivo().EsperarInactiva();
    proveedor_.dispositivo().DestruirBloque(contador_memoria_);
''', '''#if defined(DS_LSFG)
    LsfgDungLuong();
#endif
    cadena_.Destruir();
    proveedor_.dispositivo().EsperarInactiva();
#if defined(DS_LSFG)
    LsfgHuy();
    lsfg_nucleo_.Destruir();
#endif
    proveedor_.dispositivo().DestruirBloque(contador_memoria_);
'''),
('''    cadena_.Crear(proveedor_.dispositivo(), ancho, alto, 0, ventana);
''', '''#if defined(DS_LSFG)
    // Co LSFG: interval 1 de khung sinh va khung that moi anh mot nhip man hinh, khong anh nao bi bo
    cadena_.Crear(proveedor_.dispositivo(), ancho, alto, LsfgBat() ? 1 : 0, ventana, LsfgBat());
    if (LsfgBat()) lsw_nhip_bat();
#if defined(DS_LSFG_THU)
    LsfgTuThu();
#endif
#else
    cadena_.Crear(proveedor_.dispositivo(), ancho, alto, 0, ventana);
#endif
'''),
('''    ContextoSalidaDeko3d contexto(is_8bpc_out_ref, s.imagen, ancho, alto, s.version);
    return refresher(contexto);
''', '''    ContextoSalidaDeko3d contexto(is_8bpc_out_ref, s.imagen, ancho, alto, s.version);
#if defined(DS_LSFG)
    const bool ve_xong = refresher(contexto);
    if (ve_xong) lsfg_khung_game_.fetch_add(1, std::memory_order_release);
    return ve_xong;
#else
    return refresher(contexto);
#endif
'''),
('''    const int imagen = cadena_.Adquirir();
    const uint32_t ancho = cadena_.ancho(), alto = cadena_.alto();
    nucleo_.EmpezarTrabajo(++trabajo_);
''', '''    const uint32_t ancho = cadena_.ancho(), alto = cadena_.alto();
#if defined(DS_LSFG)
    // Co LSFG (va khong mo hop thoai ImGui): ve vao anh rieng, xin anh man hinh SAU khi da gui viec
    const bool lsfg = !execute_ui_drawers && LsfgSan(ancho, alto);
    if (!lsfg) LsfgCho();  // ve thang ra man: luong dua hinh phai xong truoc
    const int imagen = lsfg ? -1 : cadena_.Adquirir();
    LsfgO* const o = lsfg ? &LsfgLayO() : nullptr;
#else
    const int imagen = cadena_.Adquirir();
#endif
    nucleo_.EmpezarTrabajo(++trabajo_);
'''),
('''    dkImageViewDefaults(&vista, &cadena_.Imagen(imagen));
    dkCmdBufBindRenderTarget(c, &vista, nullptr);
    Encuadre(c, ancho, alto);
    dkCmdBufClearColorFloat''', '''#if defined(DS_LSFG)
    dkImageViewDefaults(&vista, lsfg ? &o->that : &cadena_.Imagen(imagen));
#else
    dkImageViewDefaults(&vista, &cadena_.Imagen(imagen));
#endif
    dkCmdBufBindRenderTarget(c, &vista, nullptr);
    Encuadre(c, ancho, alto);
    dkCmdBufClearColorFloat'''),
('''    nucleo_.TerminarTrabajo();

    if (execute_ui_drawers) {
''', '''#if defined(DS_LSFG)
    if (lsfg) {
      o->co_sinh = LsfgGhi(c, *o, ancho, alto);
      nucleo_.TerminarTrabajo();
      LsfgGiao();
      LsfgBao();
      return PaintResult::kPresented;
    }
    lsfg_dut_ = true;  // khung nay khong vao lich su
#endif
    nucleo_.TerminarTrabajo();

    if (execute_ui_drawers) {
'''),
(''' private:
  // Counts this image and, twice a second, writes the new text into the counter's image.
''', ''' private:
#if defined(DS_LSFG)
  // ---- LSFG x2 (Me 25/12/2026, thu vien lsfg_switch).
  // Luong ve: ve khung that vao o, chay chuoi, giao o. Luong dua hinh rieng: xin anh man hinh (cho nhip) roi blit + present,
  // nen luong ve (doc ring cua game) khong phai dung cho man hinh. Moi luc chi giu mot anh man hinh.
  struct LsfgO {
    DkMemBlock mem = nullptr;
    DkImage that{}, sinh{};
    bool ban = false, co_sinh = false;  // ban: dang cho / dang dua hinh (khoa lsfg_khoa_)
    LswVe ve{};
  };
  std::array<LsfgO, 2> lsfg_o_{};
  uint32_t lsfg_ghi_ = 0, lsfg_doc_ = 0;  // o ke tiep cua luong ve / luong dua hinh
  std::mutex lsfg_khoa_;
  std::condition_variable lsfg_co_viec_, lsfg_co_o_;
  Thread lsfg_luong_{};
  bool lsfg_luong_chay_ = false, lsfg_dung_ = false, lsfg_phai_cho_ = false;
  Nucleo lsfg_nucleo_;  // cua luong dua hinh
  uint64_t lsfg_viec_ = 0;
  LswDk* lsfg_ = nullptr;
  uint32_t lsfg_w_ = 0, lsfg_h_ = 0;
  bool lsfg_hong_ = false, lsfg_dut_ = false;
  std::atomic<uint64_t> lsfg_khung_game_{0};
  uint64_t lsfg_khung_cu_ = 0;
  uint32_t lsfg_so_that_ = 0, lsfg_so_bo_ = 0, lsfg_so_lap_ = 0, lsfg_so_cho_ = 0;
  uint64_t lsfg_sinh_cu_ = 0;
  uint64_t lsfg_bao_ = 0;
  static constexpr uint32_t kLsfgInv = DkInvalidateFlags_Image | DkInvalidateFlags_L2Cache;

  // GPU phai ranh va luong dua hinh da nghi truoc khi goi
  void LsfgHuy() {
    std::lock_guard<std::mutex> khoa(proveedor_.dispositivo().CandadoCreaciones());
    if (lsfg_) lsw_dk_destroy(lsfg_);
    lsfg_ = nullptr;
    for (LsfgO& o : lsfg_o_) {
      if (o.mem) dkMemBlockDestroy(o.mem);
      o.mem = nullptr;
    }
    lsfg_w_ = lsfg_h_ = 0;
  }

  // Cho luong dua hinh lam het viec dang co
  void LsfgCho() {
    std::unique_lock<std::mutex> k(lsfg_khoa_);
    lsfg_co_o_.wait(k, [this] { return !lsfg_o_[0].ban && !lsfg_o_[1].ban; });
  }

  void LsfgDungLuong() {
    if (!lsfg_luong_chay_) return;
    LsfgCho();
    {
      std::lock_guard<std::mutex> k(lsfg_khoa_);
      lsfg_dung_ = true;
    }
    lsfg_co_viec_.notify_all();
    threadWaitForExit(&lsfg_luong_);
    threadClose(&lsfg_luong_);
    lsfg_luong_chay_ = false;
  }

  bool LsfgSan(uint32_t ancho, uint32_t alto) {
    if (lsfg_hong_ || !LsfgBat()) return false;
    if (lsfg_ && lsfg_w_ == ancho && lsfg_h_ == alto) return true;
    Dispositivo& d = proveedor_.dispositivo();
    if (lsfg_) {
      LsfgCho();
      d.EsperarInactiva();
      LsfgHuy();
    }
    char loi[256] = {};
    lsw_set_docked(alto > 720);
    {
      std::lock_guard<std::mutex> khoa(d.CandadoCreaciones());
      lsfg_ = lsw_dk_create(d.dispositivo(), ancho, alto, loi, sizeof loi);
    }
    if (!lsfg_) {
      lsfg_hong_ = true;
      REXLOG_ERROR("[lsfg-ds] tat, choi nhu thuong: {}", loi);
      return false;
    }
    const auto bo_cuc = [&](DkImageLayout& l, uint32_t w, uint32_t h) {
      DkImageLayoutMaker m;
      dkImageLayoutMakerDefaults(&m, d.dispositivo());
      m.flags = DkImageFlags_UsageRender | DkImageFlags_Usage2DEngine;
      m.format = DkImageFormat_RGBA8_Unorm;
      m.dimensions[0] = w;
      m.dimensions[1] = h;
      dkImageLayoutInitialize(&l, &m);
    };
    DkImageLayout lt, ls;
    bo_cuc(lt, ancho, alto);
    bo_cuc(ls, lsw_dk_width(lsfg_), lsw_dk_height(lsfg_));
    const uint64_t canh = std::max<uint64_t>(dkImageLayoutGetAlignment(&ls), 0x1000);
    const uint32_t cho_sinh = uint32_t((dkImageLayoutGetSize(&lt) + canh - 1) / canh * canh);
    for (LsfgO& o : lsfg_o_) {
      o.mem = d.CrearBloque(cho_sinh + uint32_t(dkImageLayoutGetSize(&ls)),
                            DkMemBlockFlags_GpuCached | DkMemBlockFlags_Image, "LSFG: khung that + khung sinh");
      dkImageInitialize(&o.that, &lt, o.mem, 0);
      dkImageInitialize(&o.sinh, &ls, o.mem, cho_sinh);
      o.ban = false;
    }
    if (!lsfg_luong_chay_) {
      ConfigNucleo config;
      config.ranuras = 6;
      config.mb_subida = 1;
      config.kb_comandos = 64;
      config.mb_codigo = 1;
      config.mb_trozo_imagenes = 1;
      config.descriptores_imagen = 1;
      config.descriptores_sampler = 1;
      config.kb_consultas = 4;
      lsfg_nucleo_.Crear(d, config);
      const auto chay = [](void* p) { static_cast<PresentadorDeko3d*>(p)->LsfgVong(); };
      Result rc = threadCreate(&lsfg_luong_, chay, this, nullptr, 0x10000, 0x2C, -2);
      if (R_SUCCEEDED(rc)) {
        svcSetThreadCoreMask(lsfg_luong_.handle, 2, 0x7);  // viec rat nhe, nhan nao cung duoc
        rc = threadStart(&lsfg_luong_);
        if (R_FAILED(rc)) threadClose(&lsfg_luong_);
      }
      if (R_FAILED(rc)) {
        lsfg_hong_ = true;
        REXLOG_ERROR("[lsfg-ds] tat: khong tao duoc luong dua hinh 0x{:X}", rc);
        return false;
      }
      lsfg_luong_chay_ = true;
    }
    lsfg_w_ = ancho;
    lsfg_h_ = alto;
    lsfg_dut_ = true;
    REXLOG_INFO("[lsfg-ds] san sang: khung sinh {}x{}, man {}x{}", lsw_dk_width(lsfg_), lsw_dk_height(lsfg_), ancho, alto);
    return true;
  }

  // O trong ke tiep. Ca hai o con ban = man hinh cham hon game: cho mot o, khung nay khong chen khung sinh de bat kip.
  LsfgO& LsfgLayO() {
    std::unique_lock<std::mutex> k(lsfg_khoa_);
    LsfgO& o = lsfg_o_[lsfg_ghi_];
    lsfg_phai_cho_ = o.ban;
    if (o.ban) ++lsfg_so_cho_;
    lsfg_co_o_.wait(k, [&o] { return !o.ban; });
    return o;
  }

  void LsfgGiao() {
    {
      std::lock_guard<std::mutex> k(lsfg_khoa_);
      lsfg_o_[lsfg_ghi_].ban = true;
      lsfg_ghi_ ^= 1;
    }
    lsfg_co_viec_.notify_one();
  }

  void LsfgVong() {
    for (;;) {
      LsfgO* o;
      {
        std::unique_lock<std::mutex> k(lsfg_khoa_);
        lsfg_co_viec_.wait(k, [this] { return lsfg_dung_ || lsfg_o_[lsfg_doc_].ban; });
        if (!lsfg_o_[lsfg_doc_].ban) return;  // dung
        o = &lsfg_o_[lsfg_doc_];
      }
      if (o->co_sinh) {
        LsfgDua(&o->sinh, lsw_dk_width(lsfg_), lsw_dk_height(lsfg_), true, o->ve);
        g_lsfg_da_hien.fetch_add(1, std::memory_order_relaxed);
      }
      LsfgDua(&o->that, lsfg_w_, lsfg_h_, false, o->ve);
      {
        std::lock_guard<std::mutex> k(lsfg_khoa_);
        o->ban = false;  // blit da nam trong hang doi GPU: lan ve sau vao o nay se chay sau no
        lsfg_doc_ ^= 1;
      }
      lsfg_co_o_.notify_all();
    }
  }

  static void LsfgBlit(DkCmdBuf c, const DkImage* tu, uint32_t tw, uint32_t th, const DkImage* den, uint32_t dw, uint32_t dh) {
    DkImageView a, b;
    dkImageViewDefaults(&a, tu);
    dkImageViewDefaults(&b, den);
    const DkImageRect ra = {0, 0, 0, tw, th, 1}, rb = {0, 0, 0, dw, dh, 1};
    dkCmdBufBlitImage(c, &a, &ra, &b, &rb, tw == dw && th == dh ? DkBlitFlag_FilterNearest : DkBlitFlag_FilterLinear, 0);
  }

  // Khung that vua ve trong o.that: dua vao lich su, chay chuoi, chep khung sinh vao o. true = co khung sinh.
  bool LsfgGhi(DkCmdBuf c, LsfgO& o, uint32_t ancho, uint32_t alto) {
    dkCmdBufBarrier(c, DkBarrier_Full, kLsfgInv);
    lsw_nhip_chup(&o.ve);
    const uint64_t khung = lsfg_khung_game_.load(std::memory_order_acquire);
    if (khung == lsfg_khung_cu_) {  // ve lai dung khung cu: khong co gi de sinh
      ++lsfg_so_lap_;
      return false;
    }
    lsfg_khung_cu_ = khung;
    ++lsfg_so_that_;
    LswPlan p = lsw_schedule(double(armTicksToNs(armGetSystemTick())) * 1e-9, true, true);
    if (p.count > 1) p.count = 1;  // chi ho tro x2
    if (p.reset_history || lsfg_dut_) lsw_dk_reset(lsfg_);
    lsfg_dut_ = false;
    if (p.passthrough || !p.update_history) {
      ++lsfg_so_bo_;
      lsfg_dut_ = true;
      return false;
    }
    if (p.count) {
      lsw_nhip_tinh(&p);
      lsw_nhip_chup(&o.ve);
      lsw_dk_timestamps(lsfg_, p.timestamps, p.count);
    }
    const uint32_t sw = lsw_dk_width(lsfg_), sh = lsw_dk_height(lsfg_);
    LsfgBlit(c, &o.that, ancho, alto, lsw_dk_input(lsfg_), sw, sh);
    dkCmdBufBarrier(c, DkBarrier_Full, kLsfgInv);
    try {
      lsw_dk_record(lsfg_, c);
    } catch (const std::exception& e) {
      lsfg_hong_ = true;
      REXLOG_ERROR("[lsfg-ds] loi khi ghi chuoi, tat: {}", e.what());
      return false;
    }
    dkCmdBufBarrier(c, DkBarrier_Full, kLsfgInv | DkInvalidateFlags_Shader | DkInvalidateFlags_Descriptors);
    if (!p.count || !lsw_dk_ready(lsfg_) || lsfg_phai_cho_) return false;
    LsfgBlit(c, lsw_dk_generated(lsfg_, 0), sw, sh, &o.sinh, sw, sh);  // anh sinh bi ghi de o khung sau
    dkCmdBufBarrier(c, DkBarrier_Full, kLsfgInv);
    return true;
  }

  // Luong dua hinh
  void LsfgDua(const DkImage* anh, uint32_t w, uint32_t h, bool sinh, const LswVe& ve) {
    const int i = cadena_.Adquirir();
    lsfg_nucleo_.EmpezarTrabajo(++lsfg_viec_);
    DkCmdBuf c = lsfg_nucleo_.comandos();
    dkCmdBufBarrier(c, DkBarrier_Full, kLsfgInv);
    LsfgBlit(c, anh, w, h, &cadena_.Imagen(i), cadena_.ancho(), cadena_.alto());
    dkCmdBufBarrier(c, DkBarrier_Full, kLsfgInv);
    lsfg_nucleo_.TerminarTrabajo();
    lsw_nhip_nhan_ve(sinh ? 1 : 0, 0, &ve);
    cadena_.Presentar(i);
  }

#if defined(DS_LSFG_THU)
  void LsfgXuat(LsfgO& o, uint32_t k) {
    LsfgCho();
    const uint32_t w[2] = {lsfg_w_, lsw_dk_width(lsfg_)}, h[2] = {lsfg_h_, lsw_dk_height(lsfg_)};
    const DkImage* anh[2] = {&o.that, &o.sinh};
    for (int i = 0; i < 2; ++i) {
      const uint32_t bytes = (w[i] * h[i] * 4 + 0xFFFF) & ~0xFFFFu;
      DkMemBlock b = nucleo_.CrearBloqueLectura(bytes, "xuat anh thu");
      dkMemBlockFlushCpuCache(b, 0, bytes);
      nucleo_.EmpezarTrabajo(++trabajo_);
      DkCmdBuf c = nucleo_.comandos();
      dkCmdBufBarrier(c, DkBarrier_Full, kLsfgInv);
      DkImageView v;
      dkImageViewDefaults(&v, anh[i]);
      const DkImageRect r = {0, 0, 0, w[i], h[i], 1};
      const DkCopyBuf d = {dkMemBlockGetGpuAddr(b), w[i] * 4, w[i] * 4 * h[i]};
      dkCmdBufCopyImageToBuffer(c, &v, &r, &d, 0);
      dkCmdBufBarrier(c, DkBarrier_Full, DkInvalidateFlags_L2Cache);
      nucleo_.TerminarTrabajo();
      nucleo_.EsperarGpu();
      dkMemBlockFlushCpuCache(b, 0, bytes);
      char ten[128];
      std::snprintf(ten, sizeof ten, DS_LSFG_PORT "/thu_%u_%s_%ux%u.rgba", k, i ? "sinh" : "that", w[i], h[i]);
      if (FILE* f = std::fopen(ten, "wb")) { std::fwrite(dkMemBlockGetCpuAddr(b), 1, w[i] * h[i] * 4, f); std::fclose(f); }
    }
  }
  // Chi co trong ban thu (cmake -DDS_THU=ON): 25 giay hinh gia, vach trang chay ngang, 30 khung/giay
  void LsfgTuThu() {
    const uint32_t ancho = cadena_.ancho(), alto = cadena_.alto();
    REXLOG_INFO("[lsfg-thu] BAT DAU {}x{}", ancho, alto);
    uint64_t han = armTicksToNs(armGetSystemTick());
    for (uint32_t k = 0; k < 1000; ++k) {
      lsfg_khung_game_.fetch_add(1);
      if (!LsfgSan(ancho, alto)) { REXLOG_ERROR("[lsfg-thu] LsfgSan tra ve sai"); return; }
      LsfgO& o = LsfgLayO();
      nucleo_.EmpezarTrabajo(++trabajo_);
      DkCmdBuf c = nucleo_.comandos();
      nucleo_.BindDescriptores();
      DkImageView v;
      dkImageViewDefaults(&v, &o.that);
      dkCmdBufBindRenderTarget(c, &v, nullptr);
      Encuadre(c, ancho, alto);
      dkCmdBufClearColorFloat(c, 0, DkColorMask_RGBA, 0.1f, 0.15f, 0.4f, 1);
      const DkScissor s = {(k * 16) % (ancho - 120), alto / 4, 120, alto / 2};
      dkCmdBufSetScissors(c, 0, &s, 1);
      dkCmdBufClearColorFloat(c, 0, DkColorMask_RGBA, 1, 1, 1, 1);
      o.co_sinh = LsfgGhi(c, o, ancho, alto);
      nucleo_.TerminarTrabajo();
      const bool xuat = k == 600 || k == 601;
      LsfgGiao();
      if (xuat) LsfgXuat(o, k);
      LsfgBao();
      const uint64_t gio = armTicksToNs(armGetSystemTick());
      han = std::max<uint64_t>(han + 33333333ull, gio);
      if (han > gio) svcSleepThread(int64_t(han - gio));
    }
    // thu huy + tao lai giua chung (nhu luc cam dock)
    LsfgCho();
    proveedor_.dispositivo().EsperarInactiva();
    LsfgHuy();
    REXLOG_INFO("[lsfg-thu] tao lai: {}", LsfgSan(ancho, alto) ? "duoc" : "HONG");
    REXLOG_INFO("[lsfg-thu] XONG, khung sinh da hien {}", g_lsfg_da_hien.load());
    rex::FlushLogging();
  }
#endif

  void LsfgBao() {
    const uint64_t luc = armTicksToNs(armGetSystemTick());
    if (!lsfg_bao_) lsfg_bao_ = luc;
    if (luc - lsfg_bao_ < 10'000'000'000ull) return;
    const double giay = double(luc - lsfg_bao_) * 1e-9;
    char nhip[400] = {};
    lsw_nhip_bao(nhip, sizeof nhip);
    const uint64_t da_hien = g_lsfg_da_hien.load(std::memory_order_relaxed);
    const uint32_t so_sinh = uint32_t(da_hien - lsfg_sinh_cu_);
    lsfg_sinh_cu_ = da_hien;
    REXLOG_INFO("[lsfg-dem] {:.1f} s: khung that {} ({:.1f} fps), LSFG hien {}, bo qua {}, ve lai {}, cho man hinh {} -> hien thi {:.1f} fps | {}",
                giay, lsfg_so_that_, lsfg_so_that_ / giay, so_sinh, lsfg_so_bo_, lsfg_so_lap_, lsfg_so_cho_,
                (lsfg_so_that_ + so_sinh) / giay, nhip);
    lsfg_so_that_ = lsfg_so_bo_ = lsfg_so_lap_ = lsfg_so_cho_ = 0;
    lsfg_bao_ = luc;
  }
#endif

  // Counts this image and, twice a second, writes the new text into the counter's image.
'''),
]
SALTY = [
('#include "rex/ui/switch_saltynx.h"\n', '#include "rex/ui/switch_saltynx.h"\n\n// LSFG (Me): weak de ban khong LSFG van chay\nextern "C" __attribute__((weak)) unsigned long long lsw_extra_presented(void);\n'),
('''  const uint64_t ahora = armGetSystemTick();
  if (g_tick_previo != 0) {
    const uint64_t salto''', '''  const uint64_t ahora = armGetSystemTick();
  // LSFG: ticks[] = khoang trung binh giua cac anh DA HIEN (that + sinh) trong ~1 giay; bloque->fps van la khung that
  static uint64_t cua_so = 0, so_that = 0, sinh_dau = 0;
  const uint64_t sinh = lsw_extra_presented ? lsw_extra_presented() : 0;
  if (sinh != 0) {
    const uint64_t tan_so = armGetSystemTickFreq();
    if (cua_so == 0) { cua_so = ahora; sinh_dau = sinh; so_that = 0; }
    else { ++so_that; }
    if (ahora - cua_so >= tan_so) {
      const double giay = double(ahora - cua_so) / double(tan_so);
      const double hien = double(so_that + (sinh - sinh_dau)) / giay;
      const uint32_t moi_anh = hien > 0.5 ? uint32_t(double(tan_so) / hien) : 0xFFFFFFFFu;
      for (unsigned i = 0; i < 10; ++i) bloque->ticks[i] = moi_anh;
      cua_so = ahora; sinh_dau = sinh; so_that = 0;
    }
    ++g_fotogramas;
    bloque->numero_fotograma = g_fotogramas;
  } else if (g_tick_previo != 0) {
    const uint64_t salto'''),
]
def perf(p):
    t = open(p, encoding='utf-8').read()
    if 'lsw_nhip_nop' in t: return
    m = re.search(r'^(extern "C" )?Result __wrap_nwindowQueueBuffer\(NWindow\s*\*\s*(\w+),\s*s32 (\w+),\s*const NvMultiFence\s*\*\s*(\w+)\)\s*\{', t, re.M)
    assert m, 'khong thay __wrap_nwindowQueueBuffer'
    j = t.index('\n}', m.end()); than = t[m.end():j]; print('--- than ham goc:', than)
    r = re.search(r'return (\w+);', than); assert r, 'khong thay return'
    than2 = than.replace(r[0], 'if (lsw_nhip_nop && R_SUCCEEDED(%s)) lsw_nhip_nop(%s);  // LSFG: gio nop anh\n  %s' % (r[1], m[4], r[0]))
    khai = '#ifdef __cplusplus\nextern "C" {\n#endif\n__attribute__((weak)) void lsw_nhip_nop(const void*);\n#ifdef __cplusplus\n}\n#endif\n'
    # khai bao ngay sau dong #include cuoi cung dau file
    i = [x.end() for x in re.finditer(r'^#include .*\n', t[:m.start()], re.M)][-1]
    open(p + '.goc', 'w', encoding='utf-8').write(t)
    open(p, 'w', encoding='utf-8').write(t[:i] + khai + t[i:m.end()] + than2 + t[j:]); print('  sua', p[len(H):])

def cmake(g, thu, dich):
    p = f'{H}{g}-nx/{thu}/CMakeLists.txt'; t = open(p, encoding='utf-8').read()
    if 'DS_LSFG' in t: return
    open(p + '.goc', 'w', encoding='utf-8').write(t)
    khoi = f'''
# ---- Me 25/12/2026: LSFG x2 (lsfg_switch) + HD rumble that (rung_hd). Xem C:/port/tools/lsfg/ports/ds
set(LSFG_SWITCH_DEKO3D ON CACHE BOOL "" FORCE)
set(LSFG_SWITCH_VULKAN OFF CACHE BOOL "" FORCE)
set(LSFG_SWITCH_GL OFF CACHE BOOL "" FORCE)
add_subdirectory("{LSW}" lsfg_switch)
target_link_libraries({dich} PRIVATE lsfg_switch)
set_source_files_properties("{LSW}/src/nhip.cpp" PROPERTIES SKIP_PRECOMPILE_HEADERS ON)
target_compile_definitions({dich} PRIVATE DS_LSFG=1 DS_LSFG_PORT="sdmc:/switch/{g}-nx")
option(DS_THU "ban tu thu LSFG, khong phat hanh" OFF)
if(DS_THU)
  target_compile_definitions({dich} PRIVATE DS_LSFG_THU=1)
endif()
target_sources({dich} PRIVATE "{RUNG}/rung_hd.cpp")
set_source_files_properties("{RUNG}/rung_hd.cpp" PROPERTIES SKIP_PRECOMPILE_HEADERS ON COMPILE_DEFINITIONS "RUNG_TEN=\\"{g}\\"")
target_link_options({dich} PRIVATE -Wl,--wrap=hidSendVibrationValues -Wl,--wrap=audoutAppendAudioOutBuffer -Wl,--wrap=audrvVoiceAddWaveBuf)
'''
    open(p, 'w', encoding='utf-8').write(t + khoi); print('  sua', p[len(H):])

B = {'ds1': ('ds1', 'ds1'), 'ds2': ('deadspace2', 'deadspace2'), 'ds3': ('ds3', 'ds3')}
for g in (B if sys.argv[1] == 'tat_ca' else [sys.argv[1]]):
    print(g); s = f'{H}{g}-nx/sdk/'; goc(g)
    va(s + 'include/rex/ui/deko3d/nucleo.h', NUCLEO_H)
    p = s + 'src/ui/deko3d/nucleo.cpp'; t = open(p, encoding='utf-8').read()
    if 'lsfg_switch.h' not in t:
        open(p + '.goc', 'w', encoding='utf-8').write(t); a = '#include <rex/ui/deko3d/nucleo.h>\n'; assert t.count(a) == 1
        open(p, 'w', encoding='utf-8').write(t.replace(a, a + '#if defined(DS_LSFG)\n#include <lsfg_switch.h>\n#endif\n'))
    va(p, NUCLEO); va(s + 'src/ui/deko3d/presentador.cpp', PRES); va(s + 'src/ui/switch_saltynx.cpp', SALTY)
    va(s + 'src/ui/windowed_app_main_switch.cpp', [('''int main(int argc, char* argv[]) {
''', '''extern "C" int __system_argc;
extern "C" char** __system_argv;

int main(int argc, char* argv[]) {
  // Me: vai cach mo NRO (Ryujinx) khong dua argv -> dung duong dan mac dinh, khong van
  static char duong_dan[] = "sdmc:/switch/%s-nx/%s-nx.nro";
  static char* argv_du[] = {duong_dan, nullptr};
  if (argc < 1 || !argv || !argv[0]) { argc = __system_argc = 1; argv = __system_argv = argv_du; }
''' % (g, g))])
    perf(s + 'src/ui/switch_perf.cpp'); cmake(g, *B[g])
print('XONG')