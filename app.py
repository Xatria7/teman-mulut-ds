"""Dasbor Analitik & Forecasting Penjualan Teman Mulut (Tim A26-CS124, Data Science).

Jalankan lokal:
    streamlit run app.py

Sumber data default:
    - Relasional (prioritas): data/orders.csv + data/order_items.csv + data/menu_catalog.csv
    - Alternatif (flat):      data/transactions_dummy.csv
Mendukung pembaruan data melalui unggahan file CSV atau endpoint API JSON (opsional).
Seluruh data default adalah DATA DUMMY / SINTETIS hasil simulasi, bukan data historis asli UMKM.
"""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
REQUIRED_COLS = [
    "transaction_id",
    "date",
    "item_name",
    "category",
    "qty",
    "total_price",
    "payment_method",
]
NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
RANDOM_STATE = 42

st.set_page_config(
    page_title="Dasbor Analitik Teman Mulut",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(
    "<style>[data-testid='stMetricValue'] { font-size: 1.65rem; }</style>",
    unsafe_allow_html=True,
)


def rupiah(x: float) -> str:
    return "Rp" + f"{int(round(x)):,}".replace(",", ".")


def normalize_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Validasi dan rapikan tipe data transaksi agar siap dianalisis."""
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Kolom wajib tidak ditemukan: {', '.join(missing)}")

    out = df.copy()
    out["date"] = pd.to_datetime(out["date"], errors="coerce")
    out["qty"] = pd.to_numeric(out["qty"], errors="coerce")
    out["total_price"] = pd.to_numeric(out["total_price"], errors="coerce")
    out["transaction_id"] = out["transaction_id"].astype(str).str.strip()
    out["item_name"] = out["item_name"].astype(str).str.strip()
    out["category"] = out["category"].astype(str).str.strip().str.lower()
    out["payment_method"] = out["payment_method"].astype(str).str.strip().str.lower()

    if "channel" in out.columns:
        out["channel"] = out["channel"].fillna("tidak_diketahui").astype(str).str.strip().str.lower()
    if "hour" in out.columns:
        out["hour"] = pd.to_numeric(out["hour"], errors="coerce")

    out = out.dropna(subset=["date", "qty", "total_price"])
    out = out[(out["qty"] > 0) & (out["total_price"] > 0)].copy()
    out["qty"] = out["qty"].astype(int)
    out["total_price"] = out["total_price"].astype(int)
    return out


def flatten_pos_transactions(records, products=None) -> pd.DataFrame:
    """Ubah JSON bersarang dari backend teman-mulut-pos menjadi tabel transaksi datar."""
    cols = REQUIRED_COLS + ["channel", "hour"]
    if isinstance(records, dict):
        records = records.get("data", [records])
    if not records:
        return pd.DataFrame(columns=cols)

    # Bangun mapping sku -> category dari payload GET /api/v1/products
    sku_cat: dict[str, str] = {}
    prod_list = products.get("data", products) if isinstance(products, dict) else products
    if isinstance(prod_list, list):
        for prod in prod_list:
            if not isinstance(prod, dict):
                continue
            sku = str(prod.get("sku") or "").strip()
            if not sku:
                continue
            raw_cat = prod.get("category")
            if isinstance(raw_cat, dict):
                raw_cat = raw_cat.get("name") or raw_cat.get("slug") or ""
            cat = str(raw_cat or "").strip().lower() or "lainnya"
            sku_cat[sku] = cat

    rows = []
    for trx in records:
        if not isinstance(trx, dict):
            continue

        # Fallback bila payload sudah berbentuk tabel datar tanpa nested items
        if "items" not in trx and "item_name" in trx:
            rows.append(trx)
            continue

        payment = trx.get("payment")
        if not isinstance(payment, dict):
            payment = {}
        raw_status = payment.get("status")
        pay_status = str(raw_status).strip().lower() if raw_status is not None and str(raw_status).strip() else "paid"
        if pay_status != "paid":
            continue

        raw_method = payment.get("method") or trx.get("payment_method")
        pay_method = str(raw_method).strip().lower() if raw_method is not None and str(raw_method).strip() else "lainnya"

        raw_channel = trx.get("channel")
        channel = str(raw_channel).strip().lower() if raw_channel is not None and str(raw_channel).strip() else "pos"

        trx_id = str(trx.get("id") or trx.get("transaction_id") or "").strip()

        raw_dt = trx.get("createdAt") or trx.get("date")
        ts = pd.to_datetime(raw_dt, utc=True, errors="coerce")
        if pd.notna(ts):
            ts_wib = ts.tz_convert("Asia/Jakarta")
            trx_date = ts_wib.tz_localize(None).normalize()
            trx_hour = int(ts_wib.hour)
        else:
            trx_date = pd.NaT
            trx_hour = np.nan

        items = trx.get("items") or []
        if not isinstance(items, list):
            continue

        for it in items:
            if not isinstance(it, dict):
                continue
            sku = str(it.get("sku") or "").strip()
            name = str(it.get("name") or it.get("item_name") or "").strip()
            variant = str(it.get("variant") or "").strip()
            if variant and variant.lower() not in name.lower():
                item_name = f"{name} ({variant})" if name else variant
            else:
                item_name = name

            raw_item_cat = it.get("category")
            fallback_cat = str(raw_item_cat).strip().lower() if raw_item_cat is not None and str(raw_item_cat).strip() else "lainnya"
            category = sku_cat.get(sku, fallback_cat)

            qty = pd.to_numeric(it.get("qty"), errors="coerce")
            subtotal = it.get("subtotal")
            if subtotal is None:
                price = pd.to_numeric(it.get("price"), errors="coerce")
                total_price = (qty * price) if pd.notna(qty) and pd.notna(price) else it.get("total_price")
            else:
                total_price = subtotal

            rows.append(
                {
                    "transaction_id": trx_id,
                    "date": trx_date,
                    "hour": trx_hour,
                    "channel": channel,
                    "item_name": item_name,
                    "category": category,
                    "qty": qty,
                    "total_price": total_price,
                    "payment_method": pay_method,
                }
            )

    if not rows:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame(rows)


@st.cache_data
def load_default_data() -> tuple[pd.DataFrame, str]:
    """Muat dataset relasional (orders + order_items + menu_catalog) atau fallback transactions_dummy.csv."""
    orders_p = DATA_DIR / "orders.csv"
    items_p = DATA_DIR / "order_items.csv"
    menu_p = DATA_DIR / "menu_catalog.csv"

    if orders_p.exists() and items_p.exists() and menu_p.exists():
        orders = pd.read_csv(orders_p, parse_dates=["order_datetime"])
        items = pd.read_csv(items_p)
        menu = pd.read_csv(menu_p)

        orders_ok = orders[orders["status"].str.lower() == "selesai"].copy()
        merged = (
            items.merge(orders_ok, on="order_id", how="inner")
            .merge(menu[["menu_id", "name", "category"]], on="menu_id", how="left")
        )
        df = pd.DataFrame(
            {
                "transaction_id": merged["order_id"],
                "date": merged["order_datetime"].dt.normalize(),
                "hour": merged["order_datetime"].dt.hour,
                "channel": merged["channel"],
                "item_name": merged["name"],
                "category": merged["category"],
                "qty": merged["qty"],
                "total_price": merged["line_total"],
                "payment_method": merged["payment_method"],
            }
        )
        return normalize_transactions(df), "Dataset Relasional Dummy (orders + order_items + menu_catalog)"

    candidates = [DATA_DIR / "transactions_dummy.csv", HERE / "transactions_dummy.csv"]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        raise FileNotFoundError(
            "Dataset default tidak ditemukan di folder data/. Unggah file CSV melalui sidebar."
        )
    raw = pd.read_csv(path)
    return normalize_transactions(raw), f"Dataset Flat Dummy ({path.name})"


@st.cache_data
def run_forecasting(df_hash_key: tuple[int, str, str], df: pd.DataFrame) -> dict:
    """Bangun fitur time-series per produk, bandingkan 3 model (Baseline, Linear Regression, Random Forest),
    dan buat proyeksi 7 hari ke depan dengan model terbaik."""
    harian = df.groupby(["date", "item_name"], as_index=False)["qty"].sum()
    tanggal = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
    produk = sorted(df["item_name"].unique())
    grid = pd.MultiIndex.from_product([tanggal, produk], names=["date", "item_name"]).to_frame(index=False)
    harian = grid.merge(harian, how="left", on=["date", "item_name"]).fillna({"qty": 0})
    harian = harian.sort_values(["item_name", "date"]).reset_index(drop=True)

    g = harian.groupby("item_name")["qty"]
    harian["lag_1"] = g.shift(1)
    harian["lag_7"] = g.shift(7)
    harian["roll_7"] = g.transform(lambda s: s.shift(1).rolling(7).mean())
    harian["dow"] = harian["date"].dt.dayofweek
    harian["is_weekend"] = (harian["dow"] >= 5).astype(int)
    harian["is_payday"] = ((harian["date"].dt.day >= 25) | (harian["date"].dt.day <= 3)).astype(int)
    harian["t"] = (harian["date"] - harian["date"].min()).dt.days
    harian = harian.dropna().reset_index(drop=True)

    if len(harian) < 60 or harian["date"].nunique() < 35:
        return {"error": "Rentang data kurang dari 35 hari sehingga belum cukup untuk evaluasi forecasting 30 hari."}

    feature_cols = ["item_name", "dow", "is_weekend", "is_payday", "t", "lag_1", "lag_7", "roll_7"]
    X_all = pd.get_dummies(harian[feature_cols], columns=["item_name"], dtype=int)
    y_all = harian["qty"]

    batas = harian["date"].max() - pd.Timedelta(days=29)
    latih = harian["date"] < batas
    uji = ~latih

    X_train, y_train = X_all[latih], y_all[latih]
    X_test, y_test = X_all[uji], y_all[uji]

    def rmse(a, b) -> float:
        return float(np.sqrt(mean_squared_error(a, b)))

    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=200, max_depth=8, random_state=RANDOM_STATE, n_jobs=-1
        ),
    }

    preds = {"Baseline (rata-rata 7 hari)": (X_train["roll_7"].values, X_test["roll_7"].values)}
    fitted = {}
    for nama, mdl in models.items():
        mdl.fit(X_train, y_train)
        fitted[nama] = mdl
        preds[nama] = (np.clip(mdl.predict(X_train), 0, None), np.clip(mdl.predict(X_test), 0, None))

    rows = []
    for nama, (p_tr, p_te) in preds.items():
        rows.append(
            {
                "Model": nama,
                "MAE Latih": round(mean_absolute_error(y_train, p_tr), 3),
                "MAE Uji": round(mean_absolute_error(y_test, p_te), 3),
                "RMSE Uji": round(rmse(y_test, p_te), 3),
            }
        )
    tabel_fc = pd.DataFrame(rows).sort_values("MAE Uji").reset_index(drop=True)
    best_name = tabel_fc.iloc[0]["Model"]

    eval_df = harian.loc[uji, ["date", "item_name"]].copy()
    eval_df["aktual"] = y_test.values
    eval_df["prediksi"] = preds[best_name][1]

    # Latih ulang model terbaik pada seluruh data untuk proyeksi 7 hari ke depan
    future_rows = []
    last_date = harian["date"].max()
    min_date = harian["date"].min()
    history = harian[["date", "item_name", "qty"]].copy()

    if best_name in fitted:
        best_model_full = (
            LinearRegression()
            if best_name == "Linear Regression"
            else RandomForestRegressor(n_estimators=200, max_depth=8, random_state=RANDOM_STATE, n_jobs=-1)
        )
        best_model_full.fit(X_all, y_all)
    else:
        best_model_full = None

    for step in range(1, 8):
        next_date = last_date + pd.Timedelta(days=step)
        dow = next_date.dayofweek
        is_weekend = int(dow >= 5)
        is_payday = int(next_date.day >= 25 or next_date.day <= 3)
        t_val = (next_date - min_date).days

        step_records = []
        for item in produk:
            item_hist = history[history["item_name"] == item].sort_values("date")["qty"].values
            lag_1 = float(item_hist[-1]) if len(item_hist) >= 1 else 0.0
            lag_7 = float(item_hist[-7]) if len(item_hist) >= 7 else lag_1
            roll_7 = float(np.mean(item_hist[-7:])) if len(item_hist) >= 1 else 0.0
            step_records.append(
                {
                    "date": next_date,
                    "item_name": item,
                    "dow": dow,
                    "is_weekend": is_weekend,
                    "is_payday": is_payday,
                    "t": t_val,
                    "lag_1": lag_1,
                    "lag_7": lag_7,
                    "roll_7": roll_7,
                }
            )

        step_df = pd.DataFrame(step_records)
        if best_model_full is not None:
            X_next = pd.get_dummies(step_df[feature_cols], columns=["item_name"], dtype=int)
            X_next = X_next.reindex(columns=X_all.columns, fill_value=0)
            y_next = np.clip(best_model_full.predict(X_next), 0, None)
        else:
            y_next = step_df["roll_7"].values

        step_df["prediksi_porsi"] = np.round(y_next).astype(int)
        future_rows.append(step_df[["date", "item_name", "prediksi_porsi"]])
        history = pd.concat(
            [
                history,
                step_df[["date", "item_name"]].assign(qty=y_next),
            ],
            ignore_index=True,
        )

    future_df = pd.concat(future_rows, ignore_index=True)

    return {
        "error": None,
        "tabel_fc": tabel_fc,
        "best_name": best_name,
        "eval_df": eval_df,
        "future_df": future_df,
        "train_range": (harian.loc[latih, "date"].min().date(), harian.loc[latih, "date"].max().date()),
        "test_range": (harian.loc[uji, "date"].min().date(), harian.loc[uji, "date"].max().date()),
    }


# ==================== HEADER ====================
st.title("📊 Dasbor Analitik & Forecasting — Teman Mulut")
st.info(
    "**Catatan Transparansi Data (Tim A26-CS124):** Dataset default yang ditampilkan adalah **data dummy/sintetis hasil simulasi** "
    "(1 Juni–30 November 2026) untuk mendemonstrasikan cara kerja analitik dan forecasting, bukan data historis asli UMKM.",
    icon="ℹ️",
)

# ==================== LOAD & UPDATE DATA (SIDEBAR) ====================
try:
    base_df, source_label = load_default_data()
except Exception as exc:
    base_df = pd.DataFrame(columns=REQUIRED_COLS)
    source_label = "Belum ada data"
    st.error(str(exc))

with st.sidebar:
    st.header("🔄 Sumber & Pembaruan Data")
    data_mode = st.radio(
        "Pilih sumber data",
        ["Data Default (Simulasi)", "Unggah File CSV", "Koneksi API POS (JSON)"],
        index=0,
    )

    df = base_df.copy()

    if data_mode == "Unggah File CSV":
        upload_behavior = st.radio(
            "Mode unggahan",
            ["Tambahkan ke data default (simulasi transaksi baru)", "Ganti seluruh data"],
            index=0,
        )
        uploaded = st.file_uploader("Unggah file CSV transaksi", type=["csv"])
        template_csv = (
            "transaction_id,date,item_name,category,qty,total_price,payment_method,channel,hour\n"
            "TM-20261201-0001,2026-12-01,Mochi Mix,mochi,2,40000,qris,whatsapp,14\n"
            "TM-20261201-0002,2026-12-01,Dimsum Mentai,dimsum,1,30000,tunai,offline,17\n"
        )
        st.download_button(
            "⬇️ Unduh Template CSV",
            data=template_csv.encode("utf-8"),
            file_name="template_transaksi_teman_mulut.csv",
            mime="text/csv",
        )
        if uploaded is not None:
            try:
                up_df = normalize_transactions(pd.read_csv(uploaded))
                if upload_behavior.startswith("Tambahkan"):
                    df = pd.concat([base_df, up_df], ignore_index=True)
                    source_label = f"{source_label} + {uploaded.name} (+{len(up_df)} baris)"
                else:
                    df = up_df
                    source_label = f"File Unggahan ({uploaded.name}, {len(up_df)} baris)"
                st.success(f"Berhasil memuat {len(up_df)} baris dari {uploaded.name}.")
            except Exception as exc:
                st.error(f"Gagal membaca CSV: {exc}")

    elif data_mode == "Koneksi API POS (JSON)":
        api_url = st.text_input(
            "Endpoint API Transaksi (GET)",
            placeholder="https://backend-pos.onrender.com/api/v1/transactions",
        )
        api_user = st.text_input("Username (Basic Auth)", key="api_user")
        api_pass = st.text_input("Password (Basic Auth)", type="password", key="api_pass")
        b1, b2 = st.columns(2)
        fetch_clicked = b1.button("Ambil Data dari API")
        reset_clicked = b2.button("Reset Data API")

        if reset_clicked:
            st.session_state.pop("api_df", None)
            st.session_state.pop("api_source_label", None)
            st.info("Data API direset. Menampilkan data default.")

        if fetch_clicked:
            if not api_url.strip():
                st.warning("Masukkan URL endpoint API transaksi terlebih dahulu.")
            else:
                try:
                    tx_url = api_url.strip()
                    auth = (api_user.strip(), api_pass) if (api_user.strip() or api_pass) else None

                    resp = requests.get(tx_url, auth=auth, timeout=15)
                    resp.raise_for_status()
                    payload = resp.json()
                    records = payload.get("data", payload) if isinstance(payload, dict) else payload

                    # Ambil katalog /products secara aman agar gagal /products tidak menggagalkan transaksi
                    products = None
                    try:
                        parts = urlsplit(tx_url)
                        clean_path = parts.path.rstrip("/")
                        if clean_path.endswith("/transactions"):
                            prod_path = clean_path[: -len("/transactions")] + "/products"
                        else:
                            prod_path = "/api/v1/products"
                        prod_url = urlunsplit((parts.scheme, parts.netloc, prod_path, "", ""))
                        prod_resp = requests.get(prod_url, auth=auth, timeout=10)
                        prod_resp.raise_for_status()
                        products = prod_resp.json()
                    except Exception as prod_exc:
                        st.warning(
                            f"Katalog `/products` gagal dimuat ({prod_exc}); kategori memakai fallback 'lainnya'."
                        )

                    flat_df = flatten_pos_transactions(records, products=products)
                    api_df = normalize_transactions(flat_df)
                    if api_df.empty:
                        st.warning("Tidak ada transaksi berstatus 'paid' dari API.")
                    else:
                        st.session_state["api_df"] = api_df
                        st.session_state["api_source_label"] = f"API POS Live ({len(api_df)} baris)"
                        st.success(f"Terhubung! Memuat {len(api_df)} baris transaksi berstatus paid dari API.")
                except Exception as exc:
                    st.error(f"Gagal mengambil data API: {exc}. Menampilkan data sebelumnya/default sebagai cadangan.")

        if "api_df" in st.session_state and not st.session_state["api_df"].empty:
            df = st.session_state["api_df"].copy()
            source_label = st.session_state.get("api_source_label", f"API POS Live ({len(df)} baris)")

    st.caption(f"**Sumber aktif:** {source_label}")
    st.divider()

if df.empty:
    st.warning("Tidak ada data transaksi yang dapat ditampilkan.")
    st.stop()

# ==================== FILTER INTERAKTIF ====================
dmin, dmax = df["date"].min().date(), df["date"].max().date()
with st.sidebar:
    st.header("🎛️ Filter Bisnis")
    rng = st.date_input("Rentang tanggal", value=(dmin, dmax), min_value=dmin, max_value=dmax)

    categories = sorted(df["category"].dropna().unique().tolist())
    sel_cat = st.multiselect("Kategori menu", options=categories, default=categories)

    pay_methods = sorted(df["payment_method"].dropna().unique().tolist())
    sel_pay = st.multiselect("Metode pembayaran", options=pay_methods, default=pay_methods)

    has_channel = "channel" in df.columns and df["channel"].notna().any()
    if has_channel:
        channels = sorted(df["channel"].dropna().unique().tolist())
        sel_ch = st.multiselect("Kanal pemesanan", options=channels, default=channels)
    else:
        sel_ch = None

if not (isinstance(rng, (list, tuple)) and len(rng) == 2):
    st.info("Pilih tanggal awal dan tanggal akhir pada filter di sebelah kiri.")
    st.stop()

mask = (
    (df["date"].dt.date >= rng[0])
    & (df["date"].dt.date <= rng[1])
    & (df["category"].isin(sel_cat))
    & (df["payment_method"].isin(sel_pay))
)
if has_channel and sel_ch is not None:
    mask &= df["channel"].isin(sel_ch)

view = df[mask].copy()
if view.empty:
    st.warning("Tidak ada transaksi yang cocok dengan kombinasi filter saat ini.")
    st.stop()

# ==================== KPI UTAMA ====================
total_omzet = int(view["total_price"].sum())
total_trx = int(view["transaction_id"].nunique())
total_porsi = int(view["qty"].sum())
aov = total_omzet / total_trx if total_trx else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Penjualan", rupiah(total_omzet))
k2.metric("Total Transaksi", f"{total_trx:,}".replace(",", "."))
k3.metric("Total Porsi Terjual", f"{total_porsi:,}".replace(",", "."))
k4.metric("Rata-rata / Transaksi", rupiah(aov))

# ==================== TABS ====================
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "📈 Tren & Produk Terlaris",
        "🛒 Kanal & Jam Sibuk",
        "🔮 Forecasting Permintaan",
        "💡 Rekomendasi & Data",
    ]
)

# ---------- TAB 1: TREN & PRODUK ----------
with tab1:
    daily = (
        view.groupby("date", as_index=False)
        .agg(omzet=("total_price", "sum"), porsi=("qty", "sum"), transaksi=("transaction_id", "nunique"))
        .sort_values("date")
    )
    metric_choice = st.radio(
        "Tampilkan grafik tren harian berdasarkan:",
        ["Omzet (Rp)", "Jumlah Porsi", "Jumlah Transaksi"],
        horizontal=True,
    )
    col_map = {"Omzet (Rp)": "omzet", "Jumlah Porsi": "porsi", "Jumlah Transaksi": "transaksi"}
    y_col = col_map[metric_choice]

    fig_trend = px.line(
        daily,
        x="date",
        y=y_col,
        markers=True,
        title=f"Tren {metric_choice} Harian",
        labels={"date": "Tanggal", y_col: metric_choice},
    )
    fig_trend.update_layout(height=360, margin=dict(l=20, r=20, t=45, b=20))
    st.plotly_chart(fig_trend, use_container_width=True)

    c_left, c_right = st.columns(2)
    with c_left:
        top_prod = (
            view.groupby("item_name", as_index=False)
            .agg(porsi=("qty", "sum"), omzet=("total_price", "sum"))
            .sort_values("porsi", ascending=True)
        )
        fig_top = px.bar(
            top_prod,
            x="porsi",
            y="item_name",
            orientation="h",
            text="porsi",
            title="Peringkat Produk Terlaris (Jumlah Porsi)",
            labels={"porsi": "Porsi Terjual", "item_name": "Menu"},
        )
        fig_top.update_traces(textposition="outside", cliponaxis=False)
        fig_top.update_layout(
            height=360,
            xaxis_range=[0, float(top_prod["porsi"].max()) * 1.18],
            margin=dict(l=20, r=40, t=45, b=20),
        )
        st.plotly_chart(fig_top, use_container_width=True)

    with c_right:
        per_tgl = view.groupby("date")["total_price"].sum()
        rata_hari = per_tgl.groupby(per_tgl.index.dayofweek).mean().reindex(range(7), fill_value=0)
        dow_df = pd.DataFrame({"Hari": NAMA_HARI, "Rata-rata Omzet": rata_hari.values})
        fig_dow = px.bar(
            dow_df,
            x="Hari",
            y="Rata-rata Omzet",
            title="Rata-rata Omzet per Hari dalam Seminggu",
            labels={"Rata-rata Omzet": "Omzet (Rp)"},
            color="Rata-rata Omzet",
            color_continuous_scale="Blues",
        )
        fig_dow.update_layout(height=360, coloraxis_showscale=False, margin=dict(l=20, r=20, t=45, b=20))
        st.plotly_chart(fig_dow, use_container_width=True)

# ---------- TAB 2: KANAL & JAM SIBUK ----------
with tab2:
    c1, c2 = st.columns(2)
    with c1:
        if has_channel:
            ch_df = (
                view.groupby("channel", as_index=False)
                .agg(omzet=("total_price", "sum"), transaksi=("transaction_id", "nunique"))
                .sort_values("omzet", ascending=False)
            )
            fig_ch = px.bar(
                ch_df,
                x="channel",
                y="omzet",
                text="transaksi",
                title="Omzet & Jumlah Transaksi per Kanal",
                labels={"channel": "Kanal", "omzet": "Omzet (Rp)", "transaksi": "Transaksi"},
                color="channel",
            )
            fig_ch.update_traces(texttemplate="%{text} trx", textposition="outside")
            fig_ch.update_layout(height=360, showlegend=False, margin=dict(l=20, r=20, t=45, b=20))
            st.plotly_chart(fig_ch, use_container_width=True)
        else:
            st.info("Kolom `channel` tidak tersedia pada dataset yang diunggah.")

    with c2:
        pay_df = (
            view.groupby("payment_method", as_index=False)
            .agg(omzet=("total_price", "sum"), transaksi=("transaction_id", "nunique"))
            .sort_values("omzet", ascending=False)
        )
        fig_pay = px.pie(
            pay_df,
            names="payment_method",
            values="omzet",
            hole=0.45,
            title="Proporsi Omzet per Metode Pembayaran",
        )
        fig_pay.update_layout(height=360, margin=dict(l=20, r=20, t=45, b=20))
        st.plotly_chart(fig_pay, use_container_width=True)

    has_hour = "hour" in view.columns and view["hour"].notna().any()
    if has_hour:
        hour_df = (
            view.groupby("hour", as_index=False)
            .agg(transaksi=("transaction_id", "nunique"), porsi=("qty", "sum"))
            .sort_values("hour")
        )
        hour_df["jam_label"] = hour_df["hour"].astype(int).astype(str).str.zfill(2) + ":00"
        fig_hr = px.bar(
            hour_df,
            x="jam_label",
            y="transaksi",
            title="Distribusi Jam Sibuk Operasional (Jumlah Transaksi per Jam)",
            labels={"jam_label": "Jam", "transaksi": "Jumlah Transaksi"},
            color="transaksi",
            color_continuous_scale="Oranges",
        )
        fig_hr.update_layout(height=340, coloraxis_showscale=False, margin=dict(l=20, r=20, t=45, b=20))
        st.plotly_chart(fig_hr, use_container_width=True)
    else:
        st.info("Kolom jam (`hour`) tidak tersedia pada dataset yang diunggah.")

# ---------- TAB 3: FORECASTING ----------
with tab3:
    st.subheader("Evaluasi & Prediksi Permintaan Harian per Produk")
    st.caption(
        "Model dilatih pada data historis dengan fitur waktu (`dow`, `is_weekend`, `is_payday`, tren `t`) "
        "dan riwayat penjualan (`lag_1`, `lag_7`, `roll_7`) tanpa kebocoran data, lalu diuji pada 30 hari terakhir."
    )

    fc_res = run_forecasting((len(df), str(df["date"].min()), str(df["date"].max())), df)
    if fc_res.get("error"):
        st.warning(fc_res["error"])
    else:
        best_name = fc_res["best_name"]
        tabel_fc = fc_res["tabel_fc"]
        eval_df = fc_res["eval_df"]
        future_df = fc_res["future_df"]

        st.markdown(
            f"**Model Terbaik:** `{best_name}` | "
            f"**Data Latih:** {fc_res['train_range'][0]} s/d {fc_res['train_range'][1]} | "
            f"**Data Uji (30 hari terakhir):** {fc_res['test_range'][0]} s/d {fc_res['test_range'][1]}"
        )
        st.dataframe(tabel_fc, use_container_width=True, hide_index=True)

        pilihan_item = st.selectbox(
            "Pilih tampilan grafik evaluasi (30 hari terakhir):",
            ["Semua Produk (Total Harian)"] + sorted(eval_df["item_name"].unique().tolist()),
        )
        if pilihan_item == "Semua Produk (Total Harian)":
            plot_eval = eval_df.groupby("date", as_index=False)[["aktual", "prediksi"]].sum()
        else:
            plot_eval = eval_df[eval_df["item_name"] == pilihan_item].sort_values("date")

        fig_fc = go.Figure()
        fig_fc.add_trace(
            go.Scatter(
                x=plot_eval["date"],
                y=plot_eval["aktual"],
                mode="lines+markers",
                name="Aktual",
            )
        )
        fig_fc.add_trace(
            go.Scatter(
                x=plot_eval["date"],
                y=plot_eval["prediksi"],
                mode="lines+markers",
                name=f"Prediksi ({best_name})",
            )
        )
        fig_fc.update_layout(
            title=f"Aktual vs Prediksi — {pilihan_item}",
            xaxis_title="Tanggal",
            yaxis_title="Jumlah Porsi",
            height=360,
            margin=dict(l=20, r=20, t=45, b=20),
        )
        st.plotly_chart(fig_fc, use_container_width=True)

        st.subheader("📦 Estimasi Kebutuhan Stok 7 Hari ke Depan")
        pivot_future = (
            future_df.assign(tanggal=future_df["date"].dt.strftime("%Y-%m-%d"))
            .pivot(index="item_name", columns="tanggal", values="prediksi_porsi")
            .fillna(0)
            .astype(int)
        )
        pivot_future["Total 7 Hari"] = pivot_future.sum(axis=1)
        pivot_future = pivot_future.sort_values("Total 7 Hari", ascending=False)
        st.dataframe(pivot_future, use_container_width=True)
        st.caption(
            "Keterbatasan: hasil proyeksi dihitung dari data simulasi sehingga digunakan untuk memvalidasi "
            "alur kerja sistem; gunakan data transaksi asli UMKM untuk keputusan belanja bahan baku."
        )

# ---------- TAB 4: REKOMENDASI & DATA ----------
with tab4:
    st.subheader("💡 Ringkasan Temuan & Rekomendasi Operasional")
    top_item_row = view.groupby("item_name")["qty"].sum().sort_values(ascending=False)
    top_item_name, top_item_qty = top_item_row.index[0], int(top_item_row.iloc[0])

    per_tgl_rec = view.groupby("date")["total_price"].sum()
    dow_rec = per_tgl_rec.groupby(per_tgl_rec.index.dayofweek).mean()
    busiest_day = NAMA_HARI[int(dow_rec.idxmax())]
    quietest_day = NAMA_HARI[int(dow_rec.idxmin())]

    rec_lines = [
        f"- **Produk Prioritas Stok:** **{top_item_name}** menjadi produk paling laris pada periode terfilter (**{top_item_qty:,} porsi**). Pastikan bahan bakunya selalu diprioritaskan sebelum akhir pekan.".replace(",", "."),
        f"- **Pengaturan Shift & Persiapan Bahan:** Hari paling ramai adalah **{busiest_day}** (rata-rata {rupiah(dow_rec.max())}/hari) dan paling sepi **{quietest_day}** (rata-rata {rupiah(dow_rec.min())}/hari). Promo bundling bisa difokuskan pada hari {quietest_day} untuk menaikkan omzet.",
    ]
    if has_channel:
        top_ch = view.groupby("channel")["total_price"].sum().sort_values(ascending=False)
        rec_lines.append(
            f"- **Optimalisasi Kanal:** Kanal **{top_ch.index[0]}** menyumbang omzet terbesar ({rupiah(top_ch.iloc[0])}). Integrasi AI Co-Pilot membantu mempercepat input pesanan dari kanal chat/online agar kasir tidak kewalahan."
        )
    if has_hour:
        peak_hr = int(view.groupby("hour")["transaction_id"].nunique().idxmax())
        rec_lines.append(
            f"- **Antisipasi Jam Sibuk:** Lonjakan pesanan tertinggi terjadi sekitar pukul **{peak_hr:02d}:00–{peak_hr+1:02d}:00**. Siapkan bahan setengah jadi sebelum jam tersebut."
        )
    st.markdown("\n".join(rec_lines))

    st.divider()
    st.subheader("📄 Data Transaksi Terfilter")
    st.download_button(
        "⬇️ Unduh Data Terfilter (CSV)",
        data=view.to_csv(index=False).encode("utf-8"),
        file_name="teman_mulut_filtered.csv",
        mime="text/csv",
    )
    st.dataframe(view.head(500), use_container_width=True, hide_index=True)
    if len(view) > 500:
        st.caption(f"Menampilkan 500 dari {len(view):,} baris terfilter. Gunakan tombol unduh untuk seluruh data.".replace(",", "."))
