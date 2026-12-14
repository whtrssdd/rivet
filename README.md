# RIVET | Sprint 2

**Robust Invisible Verification and Embedding Technology** adalah prototype invisible watermarking berbasis Haar DWT dan block DCT 8×8 untuk Tugas Besar Sistem Multimedia (CBK2CAB3).

## Fitur

- **Sprint 1:** upload PNG/JPEG/WebP, RGB–YCbCr, Haar DWT, DCT 8×8, embedding, ekstraksi, kunci rahasia, PSNR dan SSIM.
- **Sprint 2:** simulasi JPEG, Gaussian blur, Gaussian noise, resize dan crop; pengukuran BER, bit accuracy, status verifikasi, grafik dan ekspor CSV.
- **Batch CLI:** uji banyak gambar dari folder lokal tanpa Streamlit.

## Instalasi di Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Tidak perlu menjalankan `Activate.ps1`.

## Penggunaan

1. Di tab **Embed**, unggah citra bertekstur minimal 512×512, masukkan Asset ID dan kunci, lalu unduh hasil PNG.
2. Di tab **Verify**, unggah hasil PNG dan gunakan kunci yang sama.
3. Di **Robustness Lab**, pilih serangan dan parameter, atau jalankan seluruh parameter untuk memperoleh tabel, grafik, dan CSV.
4. Untuk eksperimen pada banyak gambar, gunakan perintah berikut:

```powershell
.\.venv\Scripts\python.exe run_experiments.py --input dataset --key "kunci-uji" --output results/sprint2_results.csv
```

Simpan dataset sendiri di folder `dataset/`. Dataset dan output eksperimen diabaikan Git agar tidak tanpa sengaja mempublikasikan aset berhak cipta atau data sensitif. Jika ingin mempublikasikan hasil, pilih CSV anonim yang telah diperiksa dan jelaskan sumber serta izin dataset.

## Parameter serangan

| Serangan | Parameter |
|---|---|
| JPEG | Quality 90, 70, 50, 30 |
| Blur | Radius 0.5, 1, 2 |
| Noise | Sigma 2, 5, 10 |
| Resize | 75%, 50%, 25% lalu dikembalikan ke ukuran asli |
| Crop | 5%, 10%, 20% area total dari tepi, lalu padding pada posisi semula |

## Metrik

- PSNR dan SSIM membandingkan **citra asli** dengan citra hasil serangan.
- BER membandingkan seluruh bit paket watermark hasil ekstraksi dengan bit paket yang diharapkan, setelah majority voting.
- `Verified` memerlukan marker dan checksum valid serta payload sesuai Asset ID yang diuji.
- Jika BER kecil tetapi `Verified=False`, satu kesalahan pada marker/checksum dapat menyebabkan verifikasi gagal.

## Keterbatasan

- Belum robust terhadap crop bebas, rotasi, atau perubahan alignment yang tidak diketahui.
- Crop pada lab merupakan **crop terkontrol dengan padding**, bukan pemulihan crop bebas.
- Hasil JPEG/noise/blur bervariasi tergantung citra dan strength.
- Hash kunci dipakai untuk pemilihan blok, bukan jaminan keamanan kriptografis menyeluruh.
- Belum merupakan alat forensik atau implementasi ROBIN.

## Struktur

- `app.py`: Streamlit UI
- `watermark.py`: DWT-DCT dan watermark codec
- `attacks.py`: simulasi manipulasi
- `evaluation.py`: PSNR, SSIM, BER dan verifikasi
- `run_experiments.py`: pengujian batch CSV
- `tests/`: uji otomatis menggunakan data sintetis deterministik, **bukan** hasil eksperimen dataset nyata

## Menjalankan tes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```
