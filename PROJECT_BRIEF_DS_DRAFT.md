# Draf Isian Project Brief — Bagian Data Science (Tim A26-CS124)

Gunakan teks di bawah ini untuk langsung mengisi bagian Data Science pada dokumen `[Asah 2026] Project Brief`.

---

## Bagian 4 — Checklist Pemenuhan (Data Science)

| Learning Path / Kategori | Checklist | Status | Bukti / Penjelasan Singkat |
|---|---|---|---|
| **Data Science / Main Quest** | Merumuskan pertanyaan bisnis, melakukan data wrangling, analisis data, menyajikan temuan & rekomendasi, menyediakan data bagi tim lain, serta memeriksa ketepatan data. | Terpenuhi | Seluruh tahapan terdokumentasi di notebook `notebooks/DS_Teman_Mulut.ipynb` dan `README.md`. Verifikasi angka notebook vs dashboard Streamlit cocok 100% (4.212 transaksi selesai, 15.433 porsi, Rp351.577.000). Bukti: https://github.com/Xatria7/teman-mulut-ds/blob/main/notebooks/DS_Teman_Mulut.ipynb |
| **Data Science / Side Quest (Dasbor Bisnis)** | Dasbor interaktif Streamlit dengan indikator bisnis, filter relevan, pembaruan data (upload CSV / API), serta siap dihubungkan ke web POS. | Terpenuhi | Dasbor Streamlit (`app.py`) berupa tautan terpisah (siap diintegrasikan ke Web POS melalui koneksi API JSON), menampilkan 4 KPI, filter tanggal/kategori/kanal/pembayaran, 4 tab analitik + forecasting, fitur upload CSV (mode tambah/ganti) & adapter API POS (Basic Auth + `/products` mapping). Bukti: https://teman-mulut-ds.streamlit.app/ |
| **Data Science / Side Quest (Data untuk AI)** | Menyepakati format data dengan tim Gen-AI, pelabelan, kamus data, dan split train/test tanpa kebocoran data. | Terpenuhi | Dataset latih `intent_dataset.csv` (550 pesan sintetis LLM, 5 intent seimbang rasio 1,00), dataset uji terpisah `intent_test.csv` (68 pesan: 25 seed manual + 43 pesan luar konteks), `aturan_pelabelan.md`, `SUMBER_DATA.md`, dan `DATA_DICTIONARY.md`. Bukti: https://github.com/Xatria7/teman-mulut-ds/tree/main/data |
| **Data Science / Side Quest (Model Prediksi)** | Model forecasting permintaan, evaluasi feature engineering, split berbasis waktu, dan perbandingan ≥2 model. | Terpenuhi | Perbandingan 3 model (Baseline 7 hari, Linear Regression, Random Forest) dengan split 30 hari terakhir; Linear Regression terbaik (MAE uji 4,820 porsi, tanpa overfitting) + proyeksi stok 7 hari tampil di Streamlit. Bukti: https://github.com/Xatria7/teman-mulut-ds/blob/main/notebooks/DS_Teman_Mulut.ipynb |

---

## Bagian 5 — Ringkasan Pengujian & Evaluasi

### Baris Tambahan untuk Tabel Pengujian
| Alur / aspek diuji | Skenario dan hasil diharapkan | Hasil aktual / bukti | Kendala / tindak lanjut |
|---|---|---|---|
| **Verifikasi Ketepatan Data (Notebook vs Dasbor)** | Bandingkan total omzet, jumlah transaksi unik, dan total porsi antara `transactions_dummy.csv`, tabel relasional (`orders` + `order_items`), dan KPI Dasbor Streamlit. Seharusnya identik. | **Lulus.** Ketiganya menghasilkan 4.212 transaksi, 15.433 porsi, dan Rp351.577.000 (selisih 0). Bukti: https://github.com/Xatria7/teman-mulut-ds/blob/main/notebooks/DS_Teman_Mulut.ipynb (Bagian A5b) & dasbor Streamlit. | Tidak ada. |
| **Dasbor Analitik, Filter & Pembaruan Data** | Uji seluruh 4 tab, ubah filter rentang tanggal/kategori/kanal/metode bayar, serta uji unggah CSV dan adapter API POS JSON. Seharusnya KPI & grafik ter-update tanpa error. | **Lulus.** Seluruh 4 tab (Tren, Kanal & Jam Sibuk, Forecasting, Rekomendasi), filter, unggah CSV, serta unit test adapter JSON bersarang (`flatten_pos_transactions`) berjalan mulus tanpa error. Bukti: https://teman-mulut-ds.streamlit.app/ dan https://github.com/Xatria7/teman-mulut-ds/blob/main/app.py | Awalnya teks KPI `Rp351.577.000` sempat terpotong di layar 1280px dan label bar kanan sedikit terpotong; sudah diperbaiki dengan penyesuaian CSS font dan margin grafik, serta ditambahkan adapter JSON POS + Basic Auth. |
| **Evaluasi Model Forecasting (Data Uji 30 Hari)** | Uji 3 model pada data uji terpisah (1–30 Nov 2026) dengan MAE & RMSE serta cek selisih error latih vs uji. | **Lulus.** Linear Regression mencapai MAE uji 4,820 porsi (RMSE 5,904), lebih baik dari Baseline (5,182) dan Random Forest (5,696) tanpa overfitting. Bukti: https://github.com/Xatria7/teman-mulut-ds/blob/main/notebooks/DS_Teman_Mulut.ipynb (Bagian A4). | Tidak ada. |

### Evaluasi Model Data Science (Forecasting & Intent)
Tim membandingkan tiga model untuk **forecasting permintaan harian per produk** pada data uji terpisah (30 hari terakhir: 1–30 November 2026) menggunakan fitur kalender (`dow`, `is_weekend`, `is_payday`, `t`) dan fitur riwayat (`lag_1`, `lag_7`, `roll_7`). Hasil MAE uji adalah **Linear Regression 4,820 porsi** (RMSE 5,904), **Baseline rata-rata 7 hari 5,182 porsi** (RMSE 6,696), dan **Random Forest 5,696 porsi** (RMSE 7,284). Tim memilih **Linear Regression** karena memiliki error uji terendah dan tidak mengalami *overfitting* (MAE latih 4,879 vs MAE uji 4,820). Penambahan *feature engineering* juga terbukti menurunkan error uji Random Forest sebesar 51,6% dan Linear Regression sebesar 0,8%.

Selain itu, sebagai **validasi kualitas dataset klasifikasi 5 intent oleh tim Data Science** (dilatih pada `intent_dataset.csv` berisi **550 pesan sintetis LLM**, seimbang 110/intent dengan 5-fold *Stratified CV*, lalu diuji **sekali** pada data uji terpisah `intent_test.csv` berisi **68 pesan**: 25 seed manual + 43 pesan luar konteks), tim membandingkan TF-IDF + **Logistic Regression** (F1 macro CV `0,903`, F1 macro uji `0,853`, akurasi uji `0,868`), **Linear SVM** (F1 macro CV `0,932`, F1 macro uji `0,834`, akurasi uji `0,838`), dan **Naive Bayes** (F1 macro CV `0,819`, F1 macro uji `0,673`, akurasi uji `0,691`), dengan **Logistic Regression** sebagai model terbaik pada data uji terpisah. Keputusan pemilihan dan deployment model produksi layanan AI berada di tim Next-Gen AI.

**Keterbatasan:**
1. Seluruh dataset transaksi dan chat masih berupa data dummy/sintetis hasil simulasi sehingga performa pada operasional nyata Teman Mulut perlu divalidasi ulang setelah data transaksi asli terkumpul.
2. Pada uji terpisah intent (`intent_test.csv`), hanya tersedia 5 pesan per intent selain `lainnya` (48 pesan) sehingga skor uji kurang stabil (split acak 80/20 sebelumnya yang menghasilkan Linear SVM 0,943 terlalu optimistis karena pesan mirip bisa terpisah antara latih dan uji).
3. Dataset simulasi DS memakai 8 menu utama dari wawancara awal, sedangkan katalog POS produksi (tim Full-Stack) sudah diperluas menjadi 35 SKU.

Detail proses, pembagian data, dan tabel lengkap: https://github.com/Xatria7/teman-mulut-ds/blob/main/notebooks/DS_Teman_Mulut.ipynb

### Hasil Data Science
Pertanyaan bisnis yang dijawab adalah: (1) produk apa yang paling laris, (2) kapan hari dan jam paling ramai, (3) bagaimana kontribusi penjualan tiap kanal omnichannel, dan (4) berapa perkiraan kebutuhan porsi 7 hari ke depan. Pada 4.212 transaksi simulasi berstatus selesai (1 Juni–30 November 2026, total omzet Rp351.577.000), **Mochi Mix** (3.016 porsi) dan **Dimsum Mentai** (2.973 porsi) menjadi produk terlaris; **Sabtu** adalah hari paling ramai (rata-rata Rp2.674.500/hari) dan **Senin** paling sepi (Rp1.498.444/hari); kanal **offline** menyumbang omzet tertinggi diikuti **WhatsApp** dan **GrabFood**; serta jam sibuk terjadi pukul **18:00–19:00** dan **12:00–14:00**.

Tim memeriksa ketepatan hasil dengan mencocokkan total transaksi, total porsi, dan total omzet antara `transactions_dummy.csv`, gabungan tabel relasional (`orders.csv` + `order_items.csv`), dan KPI pada Dasbor Streamlit; ketiganya cocok 100%. Rekomendasi operasional (prioritas stok Mochi Mix & Dimsum Mentai, promo bundling hari Senin–Selasa, dan persiapan bahan sebelum jam 12:00 & 18:00) baru bersifat demonstrasi alur kerja sistem dan perlu dikalibrasi ulang menggunakan data transaksi nyata Teman Mulut.
Bukti analisis dan verifikasi: https://github.com/Xatria7/teman-mulut-ds/blob/main/notebooks/DS_Teman_Mulut.ipynb

---

## Bagian 6 — Data yang Digunakan

| Dataset / sumber | Jenis data | Fungsi dalam proyek | Izin / keterbatasan |
|---|---|---|---|
| Data Transaksi Simulasi Teman Mulut (`orders.csv`, `order_items.csv`, `menu_catalog.csv`, `transactions_dummy.csv`). Sumber: dibuat tim dengan `generate_dummy_data.py` (seed 124); https://github.com/Xatria7/teman-mulut-ds/tree/main/data | Dummy / sintetis (sebagian nama & harga menu dari wawancara UMKM). | EDA bisnis, verifikasi KPI dasbor Streamlit, dan pelatihan/evaluasi model forecasting permintaan harian. | 4.324 pesanan simulasi (4.212 selesai, 183 hari, 8 menu utama vs 35 SKU pada POS produksi). Tanpa data pribadi pelanggan. Bukan data penjualan nyata; hasil analisis & prediksi belum menggambarkan kondisi usaha sesungguhnya. |
| Dataset Intent & Evaluasi Chat Pelanggan (`intent_dataset.csv`, `intent_test.csv`, `hasil_intent.csv`). Sumber: 550 pesan sintetis LLM + 25 seed manual + 43 pesan luar konteks (digabung di `intent_test.csv`); https://github.com/Xatria7/teman-mulut-ds/blob/main/SUMBER_DATA.md | Dummy / sintetis LLM & manual tim DS. | Pelatihan (550 pesan) & uji terpisah (68 pesan: 25 seed manual + 43 luar konteks untuk *guardrail*) sebagai validasi kualitas dataset intent bagi tim Next-Gen AI. | 550 pesan latih seimbang (110/intent), 68 pesan uji (5/intent selain `lainnya` = 48), bebas PII. Belum berasal dari riwayat chat asli pelanggan UMKM. |

---

## Bagian 7 — Tautan Deliverable (Baris Data Science)

| Deliverable | Tautan | Fungsi / petunjuk akses |
|---|---|---|
| Dasbor Analitik & Forecasting (Streamlit) | https://teman-mulut-ds.streamlit.app/ | Tautan terpisah dasbor analitik (siap diintegrasikan ke Web POS melalui koneksi API JSON). Buka langsung di browser tanpa login, gunakan sidebar kiri untuk filter (tanggal, kategori, kanal, metode bayar), unggah CSV, atau hubungkan API POS dengan Basic Auth; buka 4 tab utama untuk melihat tren, kanal & jam sibuk, evaluasi + proyeksi forecasting 7 hari, serta rekomendasi bisnis. |
| Repositori Modul Data Science (GitHub) | https://github.com/Xatria7/teman-mulut-ds | Kode sumber dasbor (`app.py`), notebook terverifikasi (`notebooks/DS_Teman_Mulut.ipynb`), dataset transaksi & intent (`data/`), serta dokumentasi (`README.md`, `SUMBER_DATA.md`, `DATA_DICTIONARY.md`). |
