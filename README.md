# Data Science — Teman Mulut POS Analytics & Forecasting (Tim A26-CS124)

Modul Data Science untuk proyek Capstone Asah 2026 **Teman Mulut** (UMKM F&B di Parakanmuncang, Sumedang). Mencakup persiapan dataset transaksi & intent, analisis data eksploratif (EDA), pemodelan *forecasting* permintaan harian per produk, evaluasi model klasifikasi intent, serta **Dasbor Analitik Interaktif berbasis Streamlit**.

> **Catatan Transparansi Data:** Seluruh dataset transaksi dan percakapan pelanggan di repositori ini adalah **data dummy / sintetis hasil simulasi** (tidak memuat data pribadi pelanggan). Hasil analisis dan prediksi digunakan untuk memvalidasi alur kerja sistem, bukan menggambarkan kondisi finansial nyata Teman Mulut.

---

## 1. Pertanyaan Bisnis yang Dijawab
1. **Produk & Kategori Terlaris:** Menu apa yang paling banyak terjual sehingga perlu diprioritaskan stok bahan bakunya?
2. **Pola Hari & Jam Sibuk:** Hari dan jam berapa pesanan paling ramai serta paling sepi untuk pengaturan shift dan promo?
3. **Kontribusi Kanal Omnichannel:** Bagaimana perbandingan omzet dan jumlah transaksi antar kanal (`offline`, `whatsapp`, `grabfood`, `tiktok`, `instagram`)?
4. **Prediksi Permintaan Harian:** Berapa perkiraan jumlah porsi tiap produk yang perlu disiapkan besok dan 7 hari ke depan?

---

## 2. Struktur Folder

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
│   ├── menu_catalog.csv              # 8 menu Teman Mulut
│   ├── transactions_dummy.csv        # Tabel flat hasil join pesanan berstatus "selesai" (7.825 baris)
│   └── intent/                       # Dataset intent untuk tim Next-Gen AI
├── notebooks/
│   └── DS_Teman_Mulut.ipynb          # Notebook EDA, feature engineering, evaluasi model & verifikasi (tereksekusi)
└── assets/
    ├── grafik_forecasting.png        # Grafik aktual vs prediksi (30 hari uji)
    ├── confusion_matrix_intent.png   # Confusion matrix model intent terbaik
    ├── hasil_forecasting.csv         # Tabel metrik model forecasting
    └── hasil_intent.csv              # Tabel metrik model klasifikasi intent
```

---

## 3. Verifikasi Ketepatan Data (Notebook vs Dashboard)

Seluruh agregasi pada notebook [DS_Teman_Mulut.ipynb](notebooks/DS_Teman_Mulut.ipynb) telah dicocokkan langsung dengan angka KPI yang tampil pada Dasbor Streamlit ([app.py](app.py)):

| Sumber Data | Jumlah Baris | Transaksi Unik | Total Porsi | Total Omzet |
|---|---:|---:|---:|---:|
| `transactions_dummy.csv` | 7.825 | 4.212 | 15.433 | Rp351.577.000 |
| Relasional (`orders` + `order_items`, status `selesai`) | 7.825 | 4.212 | 15.433 | Rp351.577.000 |
| Tampilan KPI Dasbor Streamlit (`app.py`) | 7.825 | 4.212 | 15.433 | Rp351.577.000 |

**Status:** Cocok 100% (selisih = 0).

---

## 4. Perbandingan Model & Evaluasi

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

### B. Evaluasi Klasifikasi Intent (Dataset untuk Tim Next-Gen AI)
- **Dataset:** 550 pesan sintetis + manual, 5 intent (`tanya_produk`, `pemesanan`, `rekomendasi_paket`, `keluhan`, `lainnya`), rasio kelas `1,00` (seimbang: 110 pesan per kelas).
- **Pembagian Data:** Split 80/20 *stratified* (440 latih / 110 uji) + 5-fold *Stratified Cross-Validation*.

| Model | F1 Macro CV (Latih) | F1 Macro Uji | Akurasi Uji |
|---|---:|---:|---:|
| **TF-IDF + Linear SVM (Dipilih)** | **0,908** | **0,943** | **0,945** |
| TF-IDF + Logistic Regression | 0,886 | 0,915 | 0,918 |
| TF-IDF + Naive Bayes | 0,787 | 0,838 | 0,845 |

![Confusion Matrix Intent](assets/confusion_matrix_intent.png)

---

## 5. Temuan Bisnis Utama & Rekomendasi (Data Simulasi)
- **Produk Terlaris:** `Mochi Mix` (3.016 porsi) dan `Dimsum Mentai` (2.973 porsi) mendominasi permintaan — jadikan prioritas utama pengadaan bahan baku.
- **Pola Hari:** **Sabtu** paling ramai (rata-rata Rp2.674.500/hari) dan **Senin** paling sepi (rata-rata Rp1.498.444/hari) → cocok untuk promo bundling di hari Senin–Selasa.
- **Kanal Omnichannel:** `offline` menyumbang 1.920 transaksi (Rp158.598.000), diikuti `whatsapp` (845 transaksi / Rp71.958.000) dan `grabfood` (800 transaksi / Rp66.980.000).
- **Jam Sibuk:** Lonjakan pesanan tertinggi terjadi pada **18:00–19:00** (598 transaksi) dan **12:00–14:00** (1.032 transaksi gabungan) → siapkan bahan setengah jadi sebelum pukul 11:30 dan 17:30.

---

## 6. Cara Menjalankan & Deploy Dasbor Streamlit

### Menjalankan Secara Lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```
Buka browser ke `http://localhost:8501`.

### Deploy ke Streamlit Community Cloud (Gratis)
1. Push folder ini ke repositori GitHub tim.
2. Buka [share.streamlit.io](https://share.streamlit.io) → klik **New app**.
3. Pilih repositori, branch utama (`main`), dan path file `app.py` (atau `data-science/app.py` jika berada di subfolder).
4. Klik **Deploy** dan bagikan tautan *live* ke tim Full-Stack untuk diintegrasikan ke Web POS.

**Tautan Dasbor Live:** `[Isi tautan Streamlit Community Cloud setelah deploy]`
