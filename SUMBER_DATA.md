# Catatan Sumber dan Cara Pembuatan Data (Tim A26-CS124 — Data Science)

Seluruh dataset di repositori ini **bukan data operasional asli UMKM** dan **tidak mengandung data pribadi pelanggan (PII)**.

## 1. Dataset Transaksi Penjualan Dummy (`orders.csv`, `order_items.csv`, `menu_catalog.csv`, `transactions_dummy.csv`)

| File | Jenis Data | Ukuran | Cara Pembuatan |
|---|---|---|---|
| `data/orders.csv` | Dummy / sintetis | 4.324 pesanan (183 hari: 1 Jun–30 Nov 2026) | Dihasilkan oleh skrip `scripts/generate_dummy_data.py` (seed `124`) berdasarkan pola operasional hasil wawancara UMKM Teman Mulut (jam buka 09.00–21.00, 5 kanal, lonjakan akhir pekan/gajian, 3% pesanan dibatalkan). |
| `data/order_items.csv` | Dummy / sintetis | 8.023 baris item | Detail item tiap pesanan pada `orders.csv` yang berelasi dengan `menu_catalog.csv`. |
| `data/menu_catalog.csv` | Semi-primer / dummy | 8 menu | Menu & sebagian harga berasal dari wawancara 25 Oktober 2026 bersama Pak Abdul Azis (`disebut_wawancara`); sebagian harga lainnya menggunakan asumsi sementara (`asumsi_dummy`). |
| `data/transactions_dummy.csv` | Dummy / sintetis (flat) | 7.825 baris (4.212 transaksi selesai) | Hasil gabungan (*join*) `orders.csv` (status `selesai`), `order_items.csv`, dan `menu_catalog.csv` dalam format tabel tunggal untuk kemudahan pemodelan. |

## 2. Dataset Intent untuk Tim Gen-AI (`data/intent/`)

| Bagian | `source` | Jumlah | Cara Pembuatan |
|---|---|---|---|
| Batch 1 (30 per intent) | `sintetis_llm` | 150 | Dibuat dengan LLM Claude pada 02/12/2026 memakai template prompt per intent (definisi, skenario, daftar menu, gaya bahasa). Few-shot diambil dari seed manual dan dicek manual oleh tim Data Science. |
| Batch 2 (80 per intent) | `sintetis_llm` | 400 | Sama dengan batch 1, ditambah gaya Sunda, KAPITAL, typo berat, pesan panjang bercerita, pesan campuran, dan pesan sangat pendek. |
| Seed manual (`seed_test.csv`) | `manual` | 25 | Ditulis tangan oleh tim Data Science meniru gaya chat WhatsApp pelanggan. Seluruhnya dimasukkan ke test set dan **tidak** dipakai di prompt. |

**Pembersihan dan split:**
- Normalisasi teks, hapus duplikat persis, buang baris dengan konflik label atau nomor telepon.
- Pesan yang mirip (kemiripan trigram karakter ≥ 0,60) dikelompokkan dan selalu berada di split yang sama untuk mencegah kebocoran data (*data leakage*).
- Split 70/15/15 (untuk pipeline Gen-AI) dan 80/20 stratified + 5-fold CV pada notebook evaluasi DS (`random_state=42`).

## 3. Set Pertanyaan di Luar Konteks (`oos_eval.csv`) & Ekstraksi Pesanan (`extraction_examples.csv`)

- **`oos_eval.csv`**: 43 pesan berlabel `lainnya` (`sintetis_llm`, ditinjau tim Data Science) — dipakai hanya untuk menguji guardrail penolakan sopan, **tidak** dipakai melatih.
- **`extraction_examples.csv`**: 60 contoh (`text`, `expected_json`) mengikuti kontrak API `/extract-order`.

## 4. Katalog Menu

Berasal dari wawancara 25 Oktober 2026 (Pak Abdul Azis). Daftar harga yang masih berlabel `asumsi_dummy` akan diganti setelah katalog resmi final diterima dari UMKM.
