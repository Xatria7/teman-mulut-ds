# Draf Isian Project Brief — Bagian Data Science (Tim A26-CS124)

Gunakan teks di bawah ini untuk langsung mengisi bagian Data Science pada dokumen `[Asah 2026] Project Brief`. Ganti bagian `[...]` dengan tautan GitHub dan Streamlit Community Cloud setelah deploy.

---

## Bagian 4 — Checklist Pemenuhan (Data Science)

| Learning Path / Kategori | Checklist | Status | Bukti / Penjelasan Singkat |
|---|---|---|---|
| **Data Science / Main Quest** | Merumuskan pertanyaan bisnis, melakukan data wrangling, analisis data, menyajikan temuan & rekomendasi, menyediakan data bagi tim lain, serta memeriksa ketepatan data. | Terpenuhi | Seluruh tahapan terdokumentasi di notebook `notebooks/DS_Teman_Mulut.ipynb` dan `README.md`. Verifikasi angka notebook vs dashboard Streamlit cocok 100% (4.212 transaksi selesai, 15.433 porsi, Rp351.577.000). Bukti: `[tautan notebook GitHub]`. |
| **Data Science / Side Quest (Dasbor Bisnis)** | Dasbor interaktif Streamlit dengan indikator bisnis, filter relevan, pembaruan data (upload CSV / API), dan terintegrasi ke web POS. | Terpenuhi | Dasbor Streamlit (`app.py`) menampilkan 4 KPI, filter tanggal/kategori/kanal/pembayaran, 4 tab analitik + forecasting, fitur upload CSV (mode tambah/ganti) & koneksi API JSON. Bukti: `[tautan Streamlit live]`. |
| **Data Science / Side Quest (Data untuk AI)** | Menyepakati format data dengan tim Gen-AI, pelabelan, kamus data, dan split train/test tanpa kebocoran data. | Terpenuhi | Dataset 550 pesan (5 intent seimbang, rasio 1,00), `oos_eval.csv` (43 pesan), `extraction_examples.csv` (60 contoh), `aturan_pelabelan.md`, `SUMBER_DATA.md`, dan `DATA_DICTIONARY.md`. Bukti: `[tautan folder data GitHub]`. |
| **Data Science / Side Quest (Model Prediksi)** | Model forecasting permintaan, evaluasi feature engineering, split berbasis waktu, dan perbandingan ≥2 model. | Terpenuhi | Perbandingan 3 model (Baseline 7 hari, Linear Regression, Random Forest) dengan split 30 hari terakhir; Linear Regression terbaik (MAE uji 4,820 porsi, tanpa overfitting) + proyeksi stok 7 hari tampil di Streamlit. Bukti: `[tautan notebook bagian A4]`. |

---

## Bagian 5 — Ringkasan Pengujian & Evaluasi

### Baris Tambahan untuk Tabel Pengujian
| Alur / aspek diuji | Skenario dan hasil diharapkan | Hasil aktual / bukti | Kendala / tindak lanjut |
|---|---|---|---|
| **Verifikasi Ketepatan Data (Notebook vs Dasbor)** | Bandingkan total omzet, jumlah transaksi unik, dan total porsi antara `transactions_dummy.csv`, tabel relasional (`orders` + `order_items`), dan KPI Dasbor Streamlit. Seharusnya identik. | **Lulus.** Ketiganya menghasilkan 4.212 transaksi, 15.433 porsi, dan Rp351.577.000 (selisih 0). Bukti: `notebooks/DS_Teman_Mulut.ipynb` (Bagian A5b) & tangkapan layar Streamlit. | Tidak ada. |
| **Dasbor Analitik, Filter & Pembaruan Data** | Uji seluruh 4 tab, ubah filter rentang tanggal/kategori/kanal/metode bayar, serta uji fitur unggah CSV transaksi baru. Seharusnya KPI & grafik ter-update tanpa error. | **Lulus.** Seluruh 4 tab (Tren, Kanal & Jam Sibuk, Forecasting, Rekomendasi) dan filter berjalan mulus tanpa error. Bukti: `[tautan screenshot / catatan uji]`. | Awalnya teks KPI `Rp351.577.000` sempat terpotong di layar 1280px dan label bar kanan sedikit terpotong; sudah diperbaiki dengan penyesuaian CSS font dan margin grafik, lalu diuji ulang berhasil. |
| **Evaluasi Model Forecasting (Data Uji 30 Hari)** | Uji 3 model pada data uji terpisah (1–30 Nov 2026) dengan MAE & RMSE serta cek selisih error latih vs uji. | **Lulus.** Linear Regression mencapai MAE uji 4,820 porsi (RMSE 5,904), lebih baik dari Baseline (5,182) dan Random Forest (5,696) tanpa overfitting. Bukti: `notebooks/DS_Teman_Mulut.ipynb` (Bagian A4). | Tidak ada. |

### Evaluasi Model Data Science (Forecasting & Intent)
Tim membandingkan tiga model untuk **forecasting permintaan harian per produk** pada data uji terpisah (30 hari terakhir: 1–30 November 2026) menggunakan fitur kalender (`dow`, `is_weekend`, `is_payday`, `t`) dan fitur riwayat (`lag_1`, `lag_7`, `roll_7`). Hasil MAE uji adalah **Linear Regression 4,820 porsi** (RMSE 5,904), **Baseline rata-rata 7 hari 5,182 porsi** (RMSE 6,696), dan **Random Forest 5,696 porsi** (RMSE 7,284). Tim memilih **Linear Regression** karena memiliki error uji terendah dan tidak mengalami *overfitting* (MAE latih 4,879 vs MAE uji 4,820). Penambahan *feature engineering* juga terbukti menurunkan error uji Random Forest sebesar 51,6% dan Linear Regression sebesar 0,8%.

Selain itu, untuk validasi dataset **klasifikasi 5 intent** (550 pesan seimbang, split 80/20 *stratified* + 5-fold CV), tim membandingkan TF-IDF + Linear SVM (F1 macro uji 0,943), Logistic Regression (0,915), dan Naive Bayes (0,838), dengan **Linear SVM** sebagai model terbaik. **Keterbatasan:** seluruh dataset masih berupa data dummy/sintetis hasil simulasi sehingga performa pada operasional nyata Teman Mulut perlu divalidasi ulang setelah data transaksi asli terkumpul.
Detail proses, pembagian data, dan tabel lengkap: `[tautan GitHub ke notebooks/DS_Teman_Mulut.ipynb]`.

### Hasil Data Science
Pertanyaan bisnis yang dijawab adalah: (1) produk apa yang paling laris, (2) kapan hari dan jam paling ramai, (3) bagaimana kontribusi penjualan tiap kanal omnichannel, dan (4) berapa perkiraan kebutuhan porsi 7 hari ke depan. Pada 4.212 transaksi simulasi berstatus selesai (1 Juni–30 November 2026, total omzet Rp351.577.000), **Mochi Mix** (3.016 porsi) dan **Dimsum Mentai** (2.973 porsi) menjadi produk terlaris; **Sabtu** adalah hari paling ramai (rata-rata Rp2.674.500/hari) dan **Senin** paling sepi (Rp1.498.444/hari); kanal **offline** menyumbang omzet tertinggi diikuti **WhatsApp** dan **GrabFood**; serta jam sibuk terjadi pukul **18:00–19:00** dan **12:00–14:00**.

Tim memeriksa ketepatan hasil dengan mencocokkan total transaksi, total porsi, dan total omzet antara `transactions_dummy.csv`, gabungan tabel relasional (`orders.csv` + `order_items.csv`), dan KPI pada Dasbor Streamlit; ketiganya cocok 100%. Rekomendasi operasional (prioritas stok Mochi Mix & Dimsum Mentai, promo bundling hari Senin–Selasa, dan persiapan bahan sebelum jam 12:00 & 18:00) baru bersifat demonstrasi alur kerja sistem dan perlu dikalibrasi ulang menggunakan data transaksi nyata Teman Mulut.
Bukti analisis dan verifikasi: `[tautan GitHub ke notebooks/DS_Teman_Mulut.ipynb]`.

---

## Bagian 6 — Data yang Digunakan

| Dataset / sumber | Jenis data | Fungsi dalam proyek | Izin / keterbatasan |
|---|---|---|---|
| Data Transaksi Simulasi Teman Mulut (`orders.csv`, `order_items.csv`, `menu_catalog.csv`, `transactions_dummy.csv`). Sumber: dibuat tim dengan `generate_dummy_data.py` (seed 124); `[tautan folder data]`. | Dummy / sintetis (sebagian nama & harga menu dari wawancara UMKM). | EDA bisnis, verifikasi KPI dasbor Streamlit, dan pelatihan/evaluasi model forecasting permintaan harian. | 4.324 pesanan simulasi (4.212 selesai, 183 hari). Tanpa data pribadi pelanggan. Bukan data penjualan nyata; hasil analisis & prediksi belum menggambarkan kondisi usaha sesungguhnya. |
| Dataset Intent & Evaluasi Chat Pelanggan (`intent_dataset.csv`, `oos_eval.csv`, `extraction_examples.csv`). Sumber: sintetis LLM + 25 seed manual tim DS; `[tautan SUMBER_DATA.md]`. | Dummy / sintetis & manual tim. | Melatih & mengevaluasi klasifikasi 5 intent, uji guardrail luar konteks (43 pesan), dan contoh ekstraksi pesanan (60 contoh) untuk tim Next-Gen AI. | 550 pesan seimbang (110/intent), bebas PII. Belum berasal dari riwayat chat asli pelanggan UMKM. |

---

## Bagian 7 — Tautan Deliverable (Baris Data Science)

| Deliverable | Tautan | Fungsi / petunjuk akses |
|---|---|---|
| Dasbor Analitik & Forecasting (Streamlit) | `[Isi tautan Streamlit Community Cloud]` | Buka dasbor langsung di browser tanpa login. Gunakan sidebar kiri untuk memilih filter (tanggal, kategori, kanal, metode bayar) atau mengunggah file CSV transaksi baru (tersedia tombol unduh template CSV). Buka 4 tab utama untuk melihat tren, kanal & jam sibuk, evaluasi + proyeksi forecasting 7 hari, serta rekomendasi bisnis. |
