# LSFG x2 + HD rumble cho Dead Space 1, 2, 3 (VasilkovND, ReXGlue + deko3d) - 25/12/2026
Cây build: WSL `~/ds_nx/{ds1,ds2,ds3}-nx`. Chưa bản nào chạy trên Switch.
1. Vá: `python3 va_ds.py ds1|ds2|ds3|tat_ca` (tự trả file `.goc` rồi vá lại, chạy nhiều lần được).
2. Build: `bash build.sh ds2 ds3 ds1`, xem `~/ds_nx/td2.txt`: dấu phải >= 3. NRO: `ds2-nx/deadspace2/out/sw/deadspace2.nro`, `ds1-nx/ds1/out/sw/ds1.nro`, `ds3-nx/ds3/out/sw/ds3.nro`.
3. Bài tự thử LSFG: `cmake -DDS_THU=ON <thư mục out/sw>`, build, `thu_ryujinx.ps1 -g ds2 -moc 40,60,80`. Xong PHẢI `-DDS_THU=OFF` rồi build lại; kiểm `grep -c lsfg-thu` trong NRO = 0.
   Ryujinx không chạy được game này (không map được bộ nhớ khách, 0xE401), chỉ chạy được bài tự thử.
   `thu_ryujinx.ps1` cần thư mục `switch\ds2-nx` trong thẻ ảo; đã xoá sau khi thử, phải tạo lại.
4. Trên thẻ: `/switch/dsN-nx/dsN-nx.nro` + `lsfg.ini` cạnh nó (tắt: enabled = 0). Cần `/config/lsfg/Cache/Deko3D`.
5. Đo trên máy: log `[lsfg-dem]` mỗi 10 s; rung: `/config/rung_hd/thu.txt`.

Thiết kế: luồng vẽ vẽ khung thật vào ô riêng (2 ô), chạy chuỗi, giao ô; luồng đưa hình riêng xin ảnh màn hình, blit, present. Luồng vẽ không đứng chờ vsync.
Khung sau cú khựng: lịch sử bị xoá, không chèn khung sinh. Màn hình chậm hơn game: bỏ khung sinh để bắt kịp.
Bẫy: `presentador.cpp` biên dịch trong target GAME, define đặt ở `rexui` thì build không lỗi mà LSFG không có trong file.