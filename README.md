# Data Science — Teman Mulut POS Analytics & Forecasting (Tim A26-CS124)

Modul Data Science untuk proyek Capstone Asah 2026 **Teman Mulut** (UMKM F&B di Parakanmuncang, Sumedang). Mencakup perumusan masalah bisnis, persiapan dataset transaksi & intent (*data wrangling*), analisis data eksploratif (EDA), pemodelan *forecasting* permintaan harian per produk, validasi kualitas dataset klasifikasi intent, serta **Dasbor Analitik Interaktif berbasis Streamlit**.

> **Catatan Transparansi Data:** Seluruh dataset transaksi dan percakapan pelanggan di repositori ini adalah **data dummy / sintetis hasil simulasi** (tidak memuat data pribadi pelanggan). Hasil analisis dan prediksi digunakan untuk memvalidasi alur kerja sistem, bukan menggambarkan kondisi finansial nyata Teman Mulut.

---

## 1. Latar Belakang Masalah UMKM & Peran Data

Teman Mulut melayani pesanan dari berbagai kanal (*omnichannel*): transaksi langsung di gerai (`offline`), WhatsApp, GrabFood, TikTok, dan Instagram. Sebelum adanya sistem terpadu, pencatatan pesanan dan rekap penjualan masih dilakukan secara manual dan terpisah antar kanal, sehingga menimbulkan beberapa masalah operasional:
- **Risiko salah hitung & kehilangan catatan:** pesanan chat yang menumpuk pada jam sibuk berisiko terlewat, salah rekap item, atau salah hitung total tagihan.
- **Ketiadaan data terpusat:** pemilik sulit melihat performa omzet harian, menu terlaris, dan kontribusi masing-masing kanal secara *real-time* karena catatan tersebar di beberapa tempat.
- **Perencanaan stok berbasis perkiraan:** tanpa data historis yang rapi, penyiapan bahan baku (terutama untuk menu cepat laku seperti mochi dan dimsum) rawan berlebih (*overstock*) pada hari sepi atau kehabisan (*stockout*) saat akhir pekan.

**Peran Data, Dasbor, dan Forecasting dalam Solusi:**
- **Sentralisasi & Analitik Deskriptif:** menyatukan data transaksi multi-kanal ke skema terstruktur sehingga pemilik dapat memantau KPI omzet, tren harian, jam sibuk, dan peringkat produk lewat dasbor interaktif.
- **Forecasting Permintaan:** memanfaatkan pola kalender dan riwayat penjualan untuk memperkirakan kebutuhan porsi 7 hari ke depan per menu sebagai acuan persiapan bahan baku.
- **Dukungan Data untuk AI Co-Pilot:** menyusun dataset intent beserta aturan pelabelan agar tim Next-Gen AI dapat membangun klasifikasi pesan pelanggan yang terstruktur.

---

## 2. Pertanyaan Bisnis yang Dijawab
1. **Produk & Kategori Terlaris:** Menu apa yang paling banyak terjual sehingga perlu diprioritaskan stok bahan bakunya?
2. **Pola Hari & Jam Sibuk:** Hari dan jam berapa pesanan paling ramai serta paling sepi untuk pengaturan shift dan promo?
3. **Kontribusi Kanal Omnichannel:** Bagaimana perbandingan omzet dan jumlah transaksi antar kanal (`offline`, `whatsapp`, `grabfood`, `tiktok`, `instagram`)?
4. **Prediksi Permintaan Harian:** Berapa perkiraan jumlah porsi tiap produk yang perlu disiapkan besok dan 7 hari ke depan?

---

## 3. Struktur Folder

```text
teman-mulut-ds/
├── README.md                         # Dokumentasi utama modul Data Science
├── DATA_DICTIONARY.md                # Kamus data lengkap (orders, order_items, menu_catalog, transactions_dummy)
├── SUMBER_DATA.md                    # Asal, cara pembuatan, dan keterbatasan seluruh dataset
├── aturan_pelabelan.md               # Panduan pelabelan 5 intent untuk tim Gen-AI
├── PROJECT_BRIEF_DS_DRAFT.md         # Draf teks siap salin untuk Project Brief Bagian 4–7
├── requirements.txt                  # Daftar dependensi Python (siap Streamlit Community Cloud)
├── app.py                            # Aplikasi Dasbor Analitik & Forecasting (Streamlit)
├── scripts/
│   └── generate_dummy_data.py        # Skrip generator dataset relasional dummy (seed 124)
├── data/
│   ├── orders.csv                    # 4.324 pesanan (1 Jun–30 Nov 2026)
│   ├── order_items.csv               # 8.023 detail item pesanan
│   ├── menu_catalog.csv              # 8 menu utama Teman Mulut (simulasi awal)
│   ├── transactions_dummy.csv        # Tabel flat hasil join pesanan berstatus "selesai" (7.825 baris)
│   └── intent/
│       ├── intent_dataset.csv        # 550 pesan latih sintetis LLM (110 per intent)
│       ├── intent_test.csv           # 68 pesan uji terpisah (25 seed manual + 43 luar konteks)
│       └── hasil_intent.csv          # Ringkasan metrik evaluasi intent pada data uji terpisah
├── notebooks/
│   └── DS_Teman_Mulut.ipynb          # Notebook EDA, wrangling, evaluasi model & verifikasi (tereksekusi)
└── assets/
    ├── grafik_forecasting.png        # Grafik aktual vs prediksi (30 hari uji)
    ├── confusion_matrix_intent.png   # Confusion matrix model intent terbaik (data uji terpisah)
    ├── hasil_forecasting.csv         # Tabel metrik model forecasting
    └── hasil_intent.csv              # Tabel metrik evaluasi intent (sinkron dengan data/intent/hasil_intent.csv)
```

---

## 4. Ringkasan Data Wrangling

1. **Dataset Transaksi (`transactions_dummy.csv` & tabel relasional `orders.csv` + `order_items.csv` + `menu_catalog.csv`):**
   - Memfilter hanya pesanan berstatus `selesai` (4.212 dari 4.324 pesanan; ~3% `dibatalkan` disisihkan).
   - Memeriksa *missing value*, baris duplikat, serta anomali nilai (`qty <= 0` atau `total_price <= 0`) — hasil pengecekan bersih (0 error).
   - Mengagregasi jumlah porsi harian per produk dengan melengkapi seluruh tanggal pada rentang 1 Juni–30 November 2026 (hari tanpa penjualan diisi `0`).
   - Membentuk fitur kalender (`dow`, `is_weekend`, `is_payday`, `t`) dan fitur riwayat (`lag_1`, `lag_7`, `roll_7`) menggunakan `shift(1)` sebelum `rolling(7)` agar bebas *data leakage*.
2. **Dataset Intent (`data/intent/intent_dataset.csv` & `data/intent/intent_test.csv`):**
   - Melakukan normalisasi teks (penyeragaman huruf kecil, penghapusan spasi ganda/tanda baca untuk deteksi kemiripan) serta penghapusan duplikat persis.
   - Memastikan tidak ada konflik label ataupun informasi pribadi pelanggan (PII/nomor telepon).
   - Mengelompokkan pesan dengan kemiripan trigram karakter ≥ 0,60 agar pesan serupa tidak bocor antara data latih dan data uji.

---

## 5. Verifikasi Ketepatan Data (Notebook vs Dashboard)

Seluruh agregasi pada notebook [DS_Teman_Mulut.ipynb](notebooks/DS_Teman_Mulut.ipynb) telah dicocokkan langsung dengan angka KPI yang tampil pada Dasbor Streamlit ([app.py](app.py)):

| Sumber Data | Jumlah Baris | Transaksi Unik | Total Porsi | Total Omzet |
|---|---:|---:|---:|---:|
| `transactions_dummy.csv` | 7.825 | 4.212 | 15.433 | Rp351.577.000 |
| Relasional (`orders` + `order_items`, status `selesai`) | 7.825 | 4.212 | 15.433 | Rp351.577.000 |
| Tampilan KPI Dasbor Streamlit (`app.py`) | 7.825 | 4.212 | 15.433 | Rp351.577.000 |

**Status:** Cocok 100% (selisih = 0).

---

## 6. Perbandingan Model & Evaluasi

### A. Forecasting Permintaan Harian per Produk
- **Dataset:** Transaksi dummy 1 Juni–30 November 2026 (1.408 baris harian per produk setelah pembentukan lag).
- **Pembagian Data:** *Time-based split* (tidak diacak untuk mencegah kebocoran data) — Latih: `2026-06-08` s/d `2026-10-31` (1.168 baris), Uji: `2026-11-01` s/d `2026-11-30` (240 baris / 30 hari terakhir).
- **Fitur Rekayasa (*Feature Engineering*):** `dow` (hari dalam minggu), `is_weekend`, `is_payday` (tgl 25–3), tren waktu `t`, `lag_1`, `lag_7`, `roll_7` (menggunakan `shift(1)` sebelum `rolling` agar bebas *data leakage*), serta *one-hot encoding* `item_name`.

| Model | MAE Latih (porsi) | MAE Uji (porsi) | RMSE Uji (porsi) | Catatan |
|---|---:|---:|---:|---|
| **Linear Regression (Dipilih)** | **4,879** | **4,820** | **5,904** | Terbaik, stabil (tidak *overfitting*) |
| Baseline (Rata-rata 7 hari) | 5,427 | 5,182 | 6,696 | Pembanding naif |
| Random Forest (`max_depth=8`) | 3,522 | 5,696 | 7,284 | Cenderung *overfitting* pada data uji |

**Evaluasi Pengaruh Feature Engineering (pada Data Uji):**

| Model | MAE Uji (Tanpa FE: `item_name + t`) | MAE Uji (Dengan FE Lengkap) | Penurunan Error |
|---|---:|---:|---:|
| Linear Regression | 4,860 | 4,820 | +0,8% |
| Random Forest | 11,758 | 5,696 | **+51,6%** |

**Alasan Pemilihan Model:** **Linear Regression** dipilih karena menghasilkan error uji terendah (MAE `4,820` porsi, mengungguli baseline `5,182`) sekaligus tidak mengalami *overfitting* (MAE latih `4,879` ≈ MAE uji `4,820`).

![Grafik Forecasting](assets/grafik_forecasting.png)

### B. Evaluasi Klasifikasi Intent (Validasi Kualitas Dataset oleh Tim Data Science)
- **Data Latih:** `data/intent/intent_dataset.csv` berisi **550 pesan sintetis LLM** (110 pesan per intent pada 5 kelas: `tanya_produk`, `pemesanan`, `rekomendasi_paket`, `keluhan`, `lainnya`; rasio kelas `1,00` / seimbang).
- **Data Uji Terpisah:** `data/intent/intent_test.csv` berisi **68 pesan** (**25 pesan seed manual** tulisan tangan tim + **43 pesan luar konteks** berlabel `lainnya`). Seluruh 25 pesan manual hanya ditempatkan di data uji agar model diuji pada gaya bahasa alami yang belum pernah dilihat saat pelatihan.
- **Skema Evaluasi:** 5-fold *Stratified Cross-Validation* pada 550 data latih, lalu model dilatih pada seluruh data latih dan diuji **sekali** pada 68 pesan uji terpisah (`data/intent/intent_test.csv`).

| Model | F1 Macro CV (Latih) | F1 Macro Uji | Akurasi Uji |
|---|---:|---:|---:|
| **TF-IDF + Logistic Regression (Dipilih)** | **0,903** | **0,853** | **0,868** |
| TF-IDF + Linear SVM | 0,932 | 0,834 | 0,838 |
| TF-IDF + Naive Bayes | 0,819 | 0,673 | 0,691 |

**Keterbatasan & Catatan Peran Tim:**
- Data uji hanya memuat **5 pesan per intent** selain `lainnya` (48 pesan: 5 manual + 43 luar konteks), sehingga skor metrik pada data uji kurang stabil terhadap perubahan prediksi 1–2 pesan.
- Eksperimen *split* acak 80/20 sebelumnya (yang menghasilkan F1 uji Linear SVM `0,943`) bersifat terlalu optimistis karena pesan sintetis LLM yang mirip berpotensi terpisah antara data latih dan data uji.
- Evaluasi ini merupakan **validasi kualitas dataset intent oleh tim Data Science**; keputusan pemilihan arsitektur, penyetelan, dan *deployment* model produksi layanan AI berada di tim **Next-Gen AI**.

![Confusion Matrix Intent](assets/confusion_matrix_intent.png)

---

## 7. Temuan Bisnis Utama, Rekomendasi & Keterbatasan (Data Simulasi)
- **Produk Terlaris:** `Mochi Mix` (3.016 porsi) dan `Dimsum Mentai` (2.973 porsi) mendominasi permintaan — jadikan prioritas utama pengadaan bahan baku.
- **Pola Hari:** **Sabtu** paling ramai (rata-rata Rp2.674.500/hari) dan **Senin** paling sepi (rata-rata Rp1.498.444/hari) → cocok untuk promo bundling di hari Senin–Selasa.
- **Kanal Omnichannel:** `offline` menyumbang 1.920 transaksi (Rp158.598.000), diikuti `whatsapp` (845 transaksi / Rp71.958.000) dan `grabfood` (800 transaksi / Rp66.980.000).
- **Jam Sibuk:** Lonjakan pesanan tertinggi terjadi pada **18:00–19:00** (598 transaksi) dan **12:00–14:00** (1.032 transaksi gabungan) → siapkan bahan setengah jadi sebelum pukul 11:30 dan 17:30.
- **Keterbatasan Cakupan Menu:** Dataset simulasi Data Science menggunakan **8 menu utama** hasil wawancara awal dengan pemilik UMKM (`data/menu_catalog.csv`), sedangkan katalog POS produksi yang dikembangkan tim Full-Stack sudah diperluas menjadi **35 SKU** (termasuk varian rasa/ukuran). Adapter API pada `app.py` telah menangani penggabungan `name` dan `variant` agar seluruh 35 SKU dapat dianalisis tanpa tabrakan nama.

---

## 8. Cara Menjalankan & Deploy Dasbor Streamlit

### Menjalankan Secara Lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```
Buka browser ke `http://localhost:8501`.

### Deploy ke Streamlit Community Cloud (Gratis)
1. Push repositori ke GitHub: [https://github.com/Xatria7/teman-mulut-ds](https://github.com/Xatria7/teman-mulut-ds).
2. Buka [share.streamlit.io](https://share.streamlit.io) → klik **New app**.
3. Pilih repositori `Xatria7/teman-mulut-ds`, branch utama (`main`), dan path file `app.py`.
4. Klik **Deploy** dan bagikan tautan *live* ke tim Full-Stack untuk akses analitik maupun integrasi API JSON.

**Tautan Dasbor Live:** [https://teman-mulut-ds.streamlit.app/](https://teman-mulut-ds.streamlit.app/)
