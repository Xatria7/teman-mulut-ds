# Catatan Sumber dan Cara Pembuatan Data (Tim A26-CS124 — Data Science)

Seluruh dataset di repositori ini **bukan data operasional asli UMKM** dan **tidak mengandung data pribadi pelanggan (PII)**.

## 1. Dataset Transaksi Penjualan Dummy (`orders.csv`, `order_items.csv`, `menu_catalog.csv`, `transactions_dummy.csv`)

| File | Jenis Data | Ukuran | Cara Pembuatan |
|---|---|---|---|
| `data/orders.csv` | Dummy / sintetis | 4.324 pesanan (183 hari: 1 Jun–30 Nov 2026) | Dihasilkan oleh skrip `scripts/generate_dummy_data.py` (seed `124`) berdasarkan pola operasional hasil wawancara UMKM Teman Mulut (jam buka 09.00–21.00, 5 kanal, lonjakan akhir pekan/gajian, 3% pesanan dibatalkan). |
| `data/order_items.csv` | Dummy / sintetis | 8.023 baris item | Detail item tiap pesanan pada `orders.csv` yang berelasi dengan `menu_catalog.csv`. |
| `data/menu_catalog.csv` | Semi-primer / dummy | 8 menu utama | Menu & sebagian harga berasal dari wawancara 25 Oktober 2026 bersama Pak Abdul Azis (`disebut_wawancara`); sebagian harga lainnya menggunakan asumsi sementara (`asumsi_dummy`). |
| `data/transactions_dummy.csv` | Dummy / sintetis (flat) | 7.825 baris (4.212 transaksi selesai) | Hasil gabungan (*join*) `orders.csv` (status `selesai`), `order_items.csv`, dan `menu_catalog.csv` dalam format tabel tunggal untuk kemudahan pemodelan. |

## 2. Dataset Intent untuk Tim Gen-AI (`data/intent/`)

| File / Bagian | `source` | Jumlah | Cara Pembuatan |
|---|---|---:|---|
| `data/intent/intent_dataset.csv` (Batch 1: 30/intent + Batch 2: 80/intent) | `sintetis_llm` | 550 | Dibuat dengan LLM Claude pada 02/12/2026 memakai template prompt per intent (definisi, skenario, daftar menu, variasi gaya Sunda, KAPITAL, typo berat, pesan panjang, campuran, dan pesan sangat pendek). Dicek manual oleh tim Data Science dan dipakai sebagai data latih (110 pesan per intent). |
| `data/intent/intent_test.csv` (25 seed manual + 43 pesan luar konteks) | `manual` + `sintetis_llm` | 68 | Gabungan 25 seed manual tulisan tangan tim DS meniru gaya chat WhatsApp pelanggan (5 per intent, tidak dipakai di prompt/latih) dan 43 pesan luar konteks berlabel `lainnya` untuk menguji *guardrail* penolakan sopan. Total per kelas: `lainnya` (48), `tanya_produk` (5), `pemesanan` (5), `rekomendasi_paket` (5), `keluhan` (5). |
| `data/intent/hasil_intent.csv` | Hasil evaluasi | 3 baris | Tabel metrik evaluasi validasi dataset intent (5-fold Stratified CV pada `intent_dataset.csv` dan pengujian satu kali pada `intent_test.csv`). |

**Pembersihan dan pencegahan kebocoran data (*data leakage*):**
- Normalisasi teks, penghapusan duplikat persis, serta pembuangan baris yang memiliki konflik label atau memuat nomor telepon/PII.
- Pengelompokan pesan mirip (kemiripan trigram karakter ≥ 0,60) agar tidak terpisah antara data latih dan data uji.
- Pada notebook evaluasi DS (`notebooks/DS_Teman_Mulut.ipynb`), validasi dilakukan dengan 5-fold *Stratified Cross-Validation* pada `intent_dataset.csv` (550 pesan sintetis LLM) lalu diuji sekali pada data uji terpisah `intent_test.csv` (68 pesan: 25 seed manual + 43 pesan luar konteks, `random_state=42`).

## 3. Katalog Menu & Keterbatasan Cakupan SKU

- Katalog pada `data/menu_catalog.csv` berasal dari wawancara awal 25 Oktober 2026 bersama Pak Abdul Azis dan memuat **8 menu utama** sebagai dasar simulasi Data Science.
- Harga yang masih berlabel `asumsi_dummy` merupakan estimasi sementara dan akan digantikan oleh data katalog resmi UMKM.
- Pada sistem POS produksi yang dikembangkan tim Full-Stack, katalog produk sudah diperluas menjadi **35 SKU** (mencakup varian rasa dan ukuran). Keterbatasan perbedaan cakupan (8 menu simulasi vs 35 SKU produksi) dicatat secara eksplisit pada `README.md` dan `PROJECT_BRIEF_DS_DRAFT.md`.
