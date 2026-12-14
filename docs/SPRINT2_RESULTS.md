# Hasil dan Kesimpulan Sprint 2

> Sumber data: `results/sprint2_results.csv` (51 baris, hasil pengujian aktual yang diberikan kelompok).

## Konfigurasi

- Dataset: `building.png`, `landscape.png`, `object.png` (masing-masing 17 kondisi).
- Payload: `RIVET-01`; embedding strength: **40**.
- Metode: Haar DWT pada kanal Y, DCT blok 8×8 pada LL, repetisi bit 3×, key-based block permutation.
- Kondisi: tanpa manipulasi, JPEG, blur, noise, resize, crop terkontrol dengan padding.
- Metrik: PSNR, SSIM, BER, akurasi bit, dan verifikasi checksum.

## Ringkasan hasil

| Manipulasi | Uji | Berhasil | Gagal | Success rate | Rata-rata BER |
|---|---:|---:|---:|---:|---:|
| None | 3 | 3 | 0 | 100.00% | 0.00000 |
| JPEG | 12 | 12 | 0 | 100.00% | 0.00000 |
| Blur | 9 | 9 | 0 | 100.00% | 0.00000 |
| Noise | 9 | 9 | 0 | 100.00% | 0.00000 |
| Resize | 9 | 9 | 0 | 100.00% | 0.00000 |
| Crop | 9 | 2 | 7 | 22.22% | 0.06759 |

**Total: 44/51 berhasil (86.27%), 7 gagal.**

## Kualitas citra tanpa manipulasi

| Citra | PSNR (dB) | SSIM | BER | Verified |
|---|---:|---:|---:|---|
| building.png | 43.830 | 0.99467 | 0.00000 | True |
| landscape.png | 44.035 | 0.98228 | 0.00000 | True |
| object.png | 43.367 | 0.99739 | 0.00000 | True |

## Analisis crop

| Crop | Building | Landscape | Object |
|---|---|---|---|
| 5% | Berhasil | Berhasil | Gagal |
| 10% | Gagal | Gagal | Gagal |
| 20% | Gagal | Gagal | Gagal |

- Pada crop 5%, dua citra berhasil dan satu citra gagal. `object.png` memiliki BER **0,00833** (sekitar 1 bit salah dari 120 bit) sehingga checksum tidak valid.
- Pada crop 10%, seluruh citra gagal, BER **0,05833**.
- Pada crop 20%, seluruh citra gagal, BER **0,14167**.
- Crop diuji dengan **padding pada koordinat asli**. Ini bukan bukti ketahanan terhadap crop bebas atau perubahan alignment yang tidak diketahui.

## Kesimpulan

Pada konfigurasi dan tiga citra yang diuji, **44 dari 51 kondisi** berhasil diverifikasi. Seluruh uji JPEG, blur, noise, dan resize berhasil, sedangkan tujuh kegagalan berasal dari crop. Hasil ini menunjukkan ketahanan yang baik **pada parameter uji terbatas**, bukan jaminan untuk citra, key, strength, atau manipulasi lain.

Pengembangan berikutnya sebaiknya memprioritaskan sinkronisasi geometris dan redundansi multi-region untuk crop. Evaluasi tambahan perlu mencakup variasi strength, jenis citra, dan crop bebas.

## Interpretasi metrik

- PSNR/SSIM membandingkan **citra asli dengan citra hasil serangan**, sehingga pada crop dengan padding PSNR dapat sangat rendah walaupun bit masih dapat dibaca.
- BER dihitung terhadap seluruh bit paket watermark setelah majority voting.
- `Verified` memerlukan payload dan checksum yang valid. BER mendekati nol belum tentu berarti verifikasi berhasil.

## Reproduksibilitas dan batasan

- CSV ini merupakan hasil aktual dari kelompok; **bukan data simulasi yang dibuat untuk dokumentasi**.
- Tiga file gambar sumber tidak dibundel karena status lisensi publikasinya belum dipastikan.
- Uji otomatis pada `tests/` menggunakan citra sintetis untuk pengujian fungsi, bukan sebagai pengganti eksperimen tiga citra.
- Nilai hasil dapat berubah antarversi dependensi dan konfigurasi. Catat versi lingkungan untuk reproduksi yang lebih ketat.
