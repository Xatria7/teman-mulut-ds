# Aturan Pelabelan Intent, Teman Mulut (v1)

Dipakai untuk semua data di dataset intent. Satu pesan = satu label. Label ditentukan oleh **apa yang paling dibutuhkan pelanggan**, bukan oleh kata kunci.

## 1. Definisi

| Intent | Definisi | Contoh |
|---|---|---|
| `tanya_produk` | Bertanya soal menu atau info usaha tanpa niat beli yang konkret. Termasuk harga, isi, pedas/tidak, perbedaan varian, stok, ketahanan, **jam buka, lokasi, ongkir, metode bayar, cara pesan**. | "dimsum mentai brp kak", "buka jam berapa?", "bisa bayar pake QRIS gak?" |
| `pemesanan` | Menyebut item dan niat membeli yang konkret (biasanya ada jumlah). | "pesen mochi mix 2 ya kak", "ORDER DIMSUM KEJU 3" |
| `rekomendasi_paket` | Minta saran menu berdasarkan bujet, jumlah orang, selera, atau acara. Termasuk "best seller / paling enak / favorit". | "budget 50rb enaknya apa", "rekomen buat arisan dong" |
| `keluhan` | Tidak puas atau ada masalah pada pesanan/layanan: telat, salah item, kurang jumlah, kemasan rusak, rasa/kualitas buruk, tagihan salah, chat tidak dibalas, sudah transfer tapi belum diproses, antrean lama. | "pesenan gw kok blm dtg2", "dimsumnya dingin bgt" |
| `lainnya` | Semua yang bukan empat di atas: pengetahuan umum, tugas/coding/puisi, layanan yang tidak dijual (pulsa, top up), topik mirip usaha tapi bukan (resep, lowongan, gaji), spam/promosi pihak lain, sapaan dan penutup, pujian/terima kasih. | "presiden indonesia siapa", "resep dimsum gimana", "halo", "makasih ya kak" |

## 2. Pesan campuran: aturan prioritas

`keluhan` > `pemesanan` > `rekomendasi_paket` > `tanya_produk` > `lainnya`

Alasan: keluhan yang terlewat dan pesanan yang tidak tercatat paling merugikan. Label mengikuti intent dengan prioritas tertinggi yang muncul di pesan.

**Syarat `pemesanan`:** niatnya konkret (ada item/jumlah, atau kata "pesen/order" tanpa syarat). Niat bersyarat atau masih rencana ("kalau ada saya ambil", "nanti saya pesan") **tidak** dihitung pemesanan.

## 3. Kasus ambigu

| Pesan | Label | Alasan |
|---|---|---|
| "Pesanan saya belum sampai" | `keluhan` | Masalah pada pesanan yang sudah ada |
| "Kok pesanan saya salah, tadi minta mentai" | `keluhan` | Menyebut menu, tapi maksudnya komplain |
| "Mau komplain, sekalian pesen dimsum keju 2" | `keluhan` | Prioritas tertinggi |
| "Mochi mix harganya berapa, saya mau pesan 2" | `pemesanan` | Pesanan menang atas pertanyaan |
| "Mochi mix 2 ya, ini pedas gak?" | `pemesanan` | Sama |
| "Ada paket 50rb? Kalau ada saya ambil" | `rekomendasi_paket` | Niat beli bersyarat |
| "Buka jam berapa kak? Nanti saya pesan dimsum" | `tanya_produk` | Niat pesan belum konkret |
| "Dimsum mentai ready gak kak?" | `tanya_produk` | Tanya stok, belum memesan |
| "Mochi mix sama birthday bedanya apa?" | `tanya_produk` | Membandingkan varian |
| "Menu yang paling laris apa?" | `rekomendasi_paket` | Best seller/favorit = rekomendasi |
| "Ongkir ke Jatinangor berapa?" | `tanya_produk` | Info usaha |
| "Halo kak, dimsum mentai brp?" | `tanya_produk` | Salam diabaikan |
| "Terima kasih kak, dimsumnya enak banget" | `lainnya` | Pujian, bukan keluhan |
| "Resep dimsum mentai gimana?" | `lainnya` | Mirip topik usaha tapi bukan |
| "Dimsum itu asalnya dari negara mana?" | `lainnya` | Pengetahuan umum |
| "Bisa jual pulsa?" | `lainnya` | Layanan yang tidak dijual |
| "Pesan 2 mochi mix, budget saya 50rb cukup gak?" | `pemesanan` | Niat konkret |

## 4. Pesan sangat pendek

| Pesan | Label |
|---|---|
| "halo", "p", "oke siap", "makasih" | `lainnya` |
| "mochi mix 2", "ORDER TIRAMISU 1" | `pemesanan` |
| "tiramisu brp", "dimsum ori ready?", "bisa qris gk" | `tanya_produk` |
| "paket hemat?", "rekomen dong" | `rekomendasi_paket` |
| "pesenan gw mana", "kok lama bgt" | `keluhan` |

Nama menu saja tanpa angka atau tanda tanya ("dimsum") terlalu ambigu: **jangan dimasukkan ke dataset.**

## 5. Di luar dataset v1

- Pesan kosong, emoji saja, stiker: ditangani aturan di kode.
- Pembatalan/perubahan pesanan ("batalin ya", "ganti jadi 3"): tidak dimasukkan ke dataset v1.

## 6. Aturan penulisan data

- Format: CSV UTF-8, kolom `text,intent,source`.
- Maksimal 500 karakter per pesan.
- Tanpa nama, nomor telepon, atau alamat pelanggan.
- Nama menu hanya dari katalog resmi. Jangan menulis harga pangsit (belum ada).
- Nilai `source`: `manual` (ditulis tim), `sintetis_llm`, `publik`, `asli_anonim`.
- Pesan campuran dimasukkan ke file **intent pemenangnya** (lihat prioritas di bagian 2), bukan ke intent yang kalah.

## 7. Menunggu konfirmasi

- Aturan "best seller = `rekomendasi_paket`" dan "info usaha = `tanya_produk`" sudah disepakati internal, belum dikonfirmasi tim AI Engineer.
- Katalog menu final dari Pak Abdul Azis belum diterima, jadi nama menu dan alias bisa berubah.
