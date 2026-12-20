# Kamus Data: Transaksi Dummy Teman Mulut

**Sumber:** data sintetis hasil simulasi pola penjualan gerai, dibuat oleh tim Data Science A26-CS124 dengan `generate_dummy_data.py` (seed 124, bisa direproduksi).
**Bukan data historis asli UMKM.** Tidak ada data pribadi pelanggan.
**Periode:** 1 Juni 2026 – 30 November 2026 (183 hari).
**Ukuran:** 4.324 pesanan, 8.023 baris item, 8 menu.

## Tabel `orders.csv` (1 baris = 1 pesanan)

| Kolom | Tipe | Penjelasan |
|---|---|---|
| order_id | string | ID unik, format `TM-YYYYMMDD-NNNN` |
| order_datetime | datetime | Waktu pesanan, jam operasional 09.00–21.00 |
| channel | string | `offline`, `whatsapp`, `grabfood`, `instagram`, `tiktok` |
| payment_method | string | `tunai`, `qris`, `transfer`, `via_platform` |
| status | string | `selesai` atau `dibatalkan` |
| total_qty | integer | Jumlah seluruh porsi dalam pesanan |
| total_amount | integer | Total harga (rupiah) = jumlah `line_total` pesanan tersebut |
| data_source | string | Selalu `dummy_simulasi` |

## Tabel `order_items.csv` (1 baris = 1 item dalam pesanan)

| Kolom | Tipe | Penjelasan |
|---|---|---|
| order_item_id | integer | ID unik baris item |
| order_id | string | Relasi ke `orders.order_id` |
| menu_id | string | Relasi ke `menu_catalog.menu_id` |
| qty | integer | Jumlah porsi |
| unit_price | integer | Harga satuan (rupiah) saat transaksi |
| line_total | integer | `qty` × `unit_price` |

## Tabel `menu_catalog.csv` (1 baris = 1 menu)

| Kolom | Tipe | Penjelasan |
|---|---|---|
| menu_id | string | ID menu, format sesuai Rancangan Fitur AI (contoh `MOCHI_MIX`) |
| name | string | Nama menu |
| alias | string | Nama lain atau singkatan, dipisah `;` |
| category | string | `mochi`, `dimsum`, `pangsit`, `dessert` |
| price | integer | Harga satuan (rupiah) |
| price_source | string | `disebut_wawancara` atau `asumsi_dummy` |
| is_spicy | 0/1 | Pedas atau tidak |
| is_sweet | 0/1 | Manis atau tidak |
| description | string | Deskripsi singkat |

## Cara pembuatan pola

- Rata-rata sekitar 20 pesanan per hari dasar, naik bertahap sekitar 18% selama periode.
- Faktor hari: Sabtu dan Minggu paling ramai, Jumat sedikit naik, Senin–Selasa paling sepi.
- Faktor tambahan: tanggal gajian (25–3) naik 10%, 17 Agustus naik 35%, hari hujan acak turun 25%.
- Bauran kanal bergeser pelan: porsi offline turun, GrabFood dan TikTok naik.
- Jam ramai: siang (11.00–13.00) dan sore (16.00–19.00). Kanal online condong ke sore dan malam.
- Akhir pekan: mochi dan tiramisu lebih sering dipesan.
- Sekitar 3% pesanan berstatus `dibatalkan`.

## Keterbatasan (wajib dicantumkan di README)

1. Pola di data adalah pola yang kami tetapkan sendiri, sehingga hasil analisis dan forecasting menunjukkan cara kerja sistem, bukan fakta bisnis Teman Mulut.
2. Harga berstatus `asumsi_dummy` belum dikonfirmasi UMKM (Mochi Tiramisu, Dimsum Original, Dimsum Keju, Pangsit Ayam). Harga `disebut_wawancara` pun baru berasal dari rentang yang disebut narasumber. Katalog resmi akan menggantikan semuanya.
3. Satu pesanan hanya memuat satu kanal dan tidak ada atribut pelanggan, sehingga analisis per pelanggan tidak dapat dilakukan.
4. Tidak ada catatan stok, diskon, dan promo.

## Tabel Flat `transactions_dummy.csv` (1 baris = 1 item pada pesanan berstatus `selesai`)

Merupakan hasil penggabungan (*join*) dari `orders.csv` (hanya `status == "selesai"`), `order_items.csv`, dan `menu_catalog.csv` untuk memudahkan pemodelan time-series. Total: **7.825 baris**, **4.212 transaksi unik**, **15.433 porsi**, dan total omzet **Rp351.577.000** (100% identik dengan agregasi 3 tabel relasional).
