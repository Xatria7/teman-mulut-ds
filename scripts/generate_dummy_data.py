"""
Generator data transaksi DUMMY Teman Mulut (Tim A26-CS124, Data Science).

Data ini SINTETIS: dibuat dari simulasi pola penjualan gerai, BUKAN data historis
asli UMKM. Harga yang bertanda 'asumsi_dummy' di menu_catalog.csv belum
dikonfirmasi Pak Abdul Azis dan harus diganti dengan katalog resmi.

Pemakaian:  python generate_dummy_data.py [folder_output]
Reproducible: seed tetap (124).
"""
import os
import sys
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd

SEED = 124
START, END = date(2026, 6, 1), date(2026, 11, 30)
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
rng = np.random.default_rng(SEED)

# menu_id, nama, alias, kategori, harga, sumber_harga, pedas, manis, deskripsi, bobot_populer
MENU = [
    ("MOCHI_MIX", "Mochi Mix", "mochi mix;mochi campur", "mochi", 20000, "disebut_wawancara", 0, 1,
     "Mochi isi campur beberapa rasa", 0.20),
    ("MOCHI_BIRTHDAY", "Mochi Birthday", "mochi ultah;mochi birthday", "mochi", 40000, "disebut_wawancara", 0, 1,
     "Mochi varian perayaan ulang tahun", 0.05),
    ("MOCHI_TIRAMISU", "Mochi Tiramisu", "mochi tiramisu", "mochi", 25000, "asumsi_dummy", 0, 1,
     "Mochi isi tiramisu", 0.08),
    ("DIMSUM_ORIGINAL", "Dimsum Original", "dimsum ori;dimsum original", "dimsum", 20000, "asumsi_dummy", 0, 0,
     "Dimsum ayam rasa original", 0.14),
    ("DIMSUM_MENTAI", "Dimsum Mentai", "dimsum mentai;mentai", "dimsum", 30000, "disebut_wawancara", 1, 0,
     "Dimsum dengan saus mentai", 0.19),
    ("DIMSUM_KEJU", "Dimsum Keju", "dimsum keju;keju", "dimsum", 25000, "asumsi_dummy", 0, 0,
     "Dimsum isi keju", 0.12),
    ("PANGSIT_AYAM", "Pangsit Ayam", "pangsit;pangsit ayam", "pangsit", 18000, "asumsi_dummy", 0, 0,
     "Pangsit isi ayam", 0.10),
    ("TIRAMISU_CLASSIC", "Tiramisu Classic", "tiramisu;tiramisu classic", "dessert", 15000, "disebut_wawancara", 0, 1,
     "Tiramisu klasik porsi cup", 0.12),
]
cat = pd.DataFrame(MENU, columns=["menu_id", "name", "alias", "category", "price", "price_source",
                                  "is_spicy", "is_sweet", "description", "_w"])
PRICE = dict(zip(cat.menu_id, cat.price))
CATEGORY = dict(zip(cat.menu_id, cat.category))
IDS = list(cat.menu_id)
BASE_W = cat["_w"].to_numpy()

CHANNELS = ["offline", "whatsapp", "grabfood", "instagram", "tiktok"]
HOURS = np.arange(9, 21)  # buka 09.00-21.00
H_OFFLINE = np.array([.03, .05, .10, .14, .12, .06, .05, .08, .12, .12, .08, .05])
H_ONLINE = np.array([.02, .03, .07, .12, .12, .06, .04, .07, .12, .16, .13, .06])
DOW = {0: .85, 1: .85, 2: .90, 3: .95, 4: 1.10, 5: 1.40, 6: 1.30}


def channel_probs(p):
    w = np.array([0.50 - 0.08 * p, 0.20, 0.17 + 0.04 * p, 0.07, 0.06 + 0.04 * p])
    return w / w.sum()


def pay(channel):
    if channel == "offline":
        return rng.choice(["tunai", "qris"], p=[.6, .4])
    if channel == "grabfood":
        return "via_platform"
    if channel == "whatsapp":
        return rng.choice(["transfer", "tunai"], p=[.7, .3])
    return rng.choice(["transfer", "tunai"], p=[.8, .2])


days = [START + timedelta(d) for d in range((END - START).days + 1)]
n = len(days)
orders, items = [], []

for i, d in enumerate(days):
    lam = 20 * (1 + 0.18 * i / (n - 1)) * DOW[d.weekday()]
    lam *= 1.10 if (d.day >= 25 or d.day <= 3) else 1.0  # efek tanggal gajian
    lam *= 1.35 if d == date(2026, 8, 17) else 1.0        # 17 Agustus
    lam *= 0.75 if rng.random() < 0.08 else 1.0           # hari hujan
    n_orders = rng.poisson(lam * rng.gamma(20, 1 / 20))
    weekend = d.weekday() >= 5
    w = BASE_W.copy()
    for k, m in enumerate(IDS):  # akhir pekan: mochi & dessert naik
        if CATEGORY[m] in ("mochi", "dessert") and weekend:
            w[k] *= 1.3
    w = w / w.sum()

    for j in range(n_orders):
        ch = rng.choice(CHANNELS, p=channel_probs(i / (n - 1)))
        hp = H_OFFLINE if ch == "offline" else H_ONLINE
        h = rng.choice(HOURS, p=hp / hp.sum())
        ts = datetime(d.year, d.month, d.day, int(h), int(rng.integers(0, 60)), int(rng.integers(0, 60)))
        oid = f"TM-{d:%Y%m%d}-{j + 1:04d}"
        k_items = rng.choice([1, 2, 3, 4], p=[.45, .35, .15, .05] if not weekend else [.38, .35, .19, .08])
        picked = rng.choice(len(IDS), size=k_items, replace=False, p=w)
        total, tq = 0, 0
        for pk in picked:
            m = IDS[pk]
            qty = int(rng.choice([1, 2], p=[.85, .15])) if m == "MOCHI_BIRTHDAY" else \
                int(rng.choice([1, 2, 3, 4, 5, 6], p=[.50, .25, .10, .07, .05, .03]))
            lt = qty * PRICE[m]
            total += lt
            tq += qty
            items.append((oid, m, qty, PRICE[m], lt))
        orders.append((oid, ts.strftime("%Y-%m-%d %H:%M:%S"), ch, pay(ch),
                       rng.choice(["selesai", "dibatalkan"], p=[.97, .03]), tq, total, "dummy_simulasi"))

orders = pd.DataFrame(orders, columns=["order_id", "order_datetime", "channel", "payment_method",
                                       "status", "total_qty", "total_amount", "data_source"])
items = pd.DataFrame(items, columns=["order_id", "menu_id", "qty", "unit_price", "line_total"])
items.insert(0, "order_item_id", range(1, len(items) + 1))

os.makedirs(OUT, exist_ok=True)
cat.drop(columns="_w").to_csv(f"{OUT}/menu_catalog.csv", index=False, encoding="utf-8")
orders.to_csv(f"{OUT}/orders.csv", index=False, encoding="utf-8")
items.to_csv(f"{OUT}/order_items.csv", index=False, encoding="utf-8")
print(f"orders={len(orders)} order_items={len(items)} menu={len(cat)} -> {OUT}")
