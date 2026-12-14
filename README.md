# RIVET | Progress Sprint 1

**Robust Invisible Verification and Embedding Technology** adalah prototype invisible watermarking citra berbasis Haar DWT dan block DCT 8×8 untuk Tugas Besar Sistem Multimedia (CBK2CAB3), Kelompok 2.

## Cakupan Sprint 1

- Upload dan validasi format PNG, JPEG, WebP
- Konversi RGB ke YCbCr dan Haar DWT pada kanal Y
- DCT pada blok 8×8 sub-band LL
- Pembentukan paket Asset ID, marker, panjang, dan checksum
- Penentuan urutan blok dengan kunci rahasia
- Embedding dan ekstraksi watermark tanpa manipulasi
- PSNR dan SSIM
- UI Streamlit (Embed dan Verify)

**Belum termasuk Sprint 1:** JPEG attack, blur, noise, resize, crop, BER, dashboard eksperimen. Semua itu direncanakan untuk Sprint 2.

## Menjalankan di Windows PowerShell (VS Code)

Buka terminal pada folder repository ini:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Tidak perlu menjalankan `Activate.ps1`, sehingga tidak terkena pembatasan execution policy PowerShell.

## Cara menguji

1. Buka tab **Embed Watermark**.
2. Unggah gambar bertekstur dengan ukuran minimal 512×512 piksel.
3. Masukkan Asset ID `RIVET-01`, kunci rahasia yang Anda pilih, dan strength awal `40`.
4. Klik **Embed**, catat PSNR/SSIM, lalu unduh hasil sebagai PNG.
5. Buka tab **Verify Watermark**, unggah PNG hasil embedding, lalu masukkan kunci yang sama.
6. Coba ulang dengan kunci berbeda. Verifikasi seharusnya gagal.

**Catatan:** Output harus disimpan sebagai PNG untuk pengujian tanpa serangan. Ekstraksi tidak dijamin pada semua citra/parameter; JPEG, crop, dan resize dapat merusak watermark.

## Struktur

- `app.py`: UI Streamlit
- `watermark.py`: implementasi Haar DWT, DCT, embedding, extraction, dan metrik
- `tests/test_watermark.py`: uji round-trip sederhana
- `requirements.txt`: dependensi
- `.gitignore`: pengecualian file lokal

## Status

Sprint 1: prototype dasar. Hasil uji pada dataset kelompok dan screenshot disiapkan terpisah untuk laporan. Tidak mengklaim ROBIN maupun algoritma DWT-DCT sebagai invensi baru.

## Tim

Kelompok 2, Sistem Multimedia. Tambahkan nama dan kontribusi anggota berdasarkan kesepakatan tim sebelum publikasi.

## Lisensi

Belum ditentukan. Seluruh anggota dan pihak kampus yang relevan perlu menyepakati lisensi dan kepemilikan sebelum repository dibuat publik. Jangan mengunggah dataset berhak cipta atau secret key asli.
