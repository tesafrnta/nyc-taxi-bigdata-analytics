"""
Dashboard NYC Yellow Taxi Trip Analytics — Januari–Maret 2025
Jalankan: streamlit run app.py
Jika CSV ETL belum tersedia, aplikasi memakai dummy data (untuk preview saja).
"""
from pathlib import Path
import html
import textwrap
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "output_agregasi"
DEFAULT_MONTHS = ["2025-01", "2025-02", "2025-03"]
MONTH_NAMES = {
    "Semua Bulan": "Semua Bulan (Gabungan)",
    "2025-01": "Januari 2025",
    "2025-02": "Februari 2025",
    "2025-03": "Maret 2025",
}
SHORT_MONTH_NAMES = {
    "2025-01": "Januari",
    "2025-02": "Februari",
    "2025-03": "Maret",
}

PRIMARY_BLUE = "#0B4EA2"
SKY_BLUE = "#0284C7"
TAXI_AMBER = "#D97706"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#64748B"

st.set_page_config(
    page_title="NYC Yellow Taxi Analytics",
    page_icon="🚕",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def html_block(markup):
    """Render HTML tanpa indentasi agar tidak dianggap code block oleh Markdown."""
    cleaned = "\n".join(line.lstrip() for line in textwrap.dedent(markup).splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


def inject_css():
    html_block(
        """
        <style>
        header[data-testid="stHeader"] { display: none; }
        [data-testid="stSidebar"] { display: none; }
        [data-testid="stSidebarCollapsedControl"] { display: none; }
        #MainMenu { visibility: hidden; }
        footer { visibility: hidden; }

        .stApp {
            background-color: #F4F7FA;
            color: #0F172A;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }
        .block-container {
            padding-top: 0.9rem;
            padding-bottom: 2rem;
            padding-left: 1.8rem;
            padding-right: 1.8rem;
            max-width: 1380px;
        }

        /* Top bar */
        .topbar {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 0.75rem 1.25rem;
            margin-bottom: 1rem;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
        }
        .brand-wrap {
            display: flex;
            align-items: center;
            gap: 0.7rem;
        }
        .brand-icon {
            width: 36px;
            height: 36px;
            border-radius: 9px;
            background: #EFF6FF;
            border: 1px solid #BFDBFE;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.15rem;
        }
        .brand-title {
            font-size: 1rem;
            font-weight: 700;
            color: #0F172A;
            line-height: 1.15;
        }
        .brand-sub {
            font-size: 0.68rem;
            font-weight: 700;
            color: #64748B;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            margin-top: 2px;
        }
        .topbar-right {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.55rem;
        }
        .pill-status, .pill-meta {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 0.35rem 0.8rem;
            border-radius: 999px;
            border: 1px solid #E2E8F0;
            background: #F8FAFC;
            color: #1E293B;
        }
        .pill-status.ok {
            background: #F0FDF4;
            border-color: #BBF7D0;
            color: #166534;
        }
        .pill-status.warn {
            background: #FFFBEB;
            border-color: #FDE68A;
            color: #92400E;
        }
        .dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            display: inline-block;
        }
        .dot.ok { background: #16A34A; }
        .dot.warn { background: #D97706; }

        /* Left panel header */
        .profile-banner {
            background: linear-gradient(180deg, #E3F2FA 0%, #F2F9FD 100%);
            border: 1px solid #DCEAF3;
            border-radius: 12px;
            padding: 1.1rem 0.9rem 0.95rem 0.9rem;
            text-align: center;
            margin-bottom: 0.85rem;
        }
        .avatar-circle {
            width: 64px;
            height: 64px;
            border-radius: 16px;
            background: #FFFFFF;
            border: 2px solid #BAE6FD;
            margin: 0 auto 0.55rem auto;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.85rem;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05);
        }
        .code-pill {
            display: inline-block;
            background: #0F172A;
            color: #FFFFFF;
            font-size: 0.67rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            padding: 0.16rem 0.55rem;
            border-radius: 999px;
            margin-bottom: 0.35rem;
        }
        .profile-name {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0F172A;
            margin: 0;
        }
        .profile-role {
            font-size: 0.8rem;
            font-weight: 600;
            color: #0284C7;
            margin-top: 2px;
        }

        /* Stacked metric boxes */
        .mini-stat-box {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 0.7rem 0.85rem;
            margin-bottom: 0.55rem;
        }
        .mini-stat-label {
            font-size: 0.76rem;
            color: #64748B;
            font-weight: 500;
            margin-bottom: 0.15rem;
        }
        .mini-stat-val {
            font-size: 1.25rem;
            font-weight: 700;
            color: #0F172A;
            font-variant-numeric: tabular-nums;
            line-height: 1.2;
        }
        .mini-stat-sub {
            font-size: 0.72rem;
            color: #64748B;
            margin-top: 2px;
        }

        /* Key-value metadata rows */
        .kv-list {
            margin: 0.7rem 0 0.4rem 0;
        }
        .kv-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.34rem 0;
            border-bottom: 1px dashed #F1F5F9;
            font-size: 0.8rem;
            gap: 0.5rem;
        }
        .kv-row:last-child { border-bottom: none; }
        .kv-k { color: #64748B; }
        .kv-v {
            color: #0F172A;
            font-weight: 600;
            font-variant-numeric: tabular-nums;
            text-align: right;
        }
        .kv-badge {
            background: #ECFDF5;
            color: #047857;
            border: 1px solid #A7F3D0;
            font-size: 0.7rem;
            font-weight: 600;
            padding: 0.12rem 0.45rem;
            border-radius: 6px;
        }

        /* Card titles inside bordered containers */
        .card-head {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            gap: 0.5rem;
            margin-bottom: 0.15rem;
        }
        .card-title {
            font-size: 1.02rem;
            font-weight: 700;
            color: #0F172A;
            margin: 0;
        }
        .card-sub {
            font-size: 0.8rem;
            color: #64748B;
            margin: 0 0 0.75rem 0;
        }
        .count-chip {
            background: #EFF6FF;
            color: #0B4EA2;
            border: 1px solid #DBEAFE;
            font-size: 0.72rem;
            font-weight: 700;
            padding: 0.15rem 0.55rem;
            border-radius: 999px;
            white-space: nowrap;
        }

        /* Ranked zone list rows (Riwayat style) */
        .zone-row {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 9px;
            padding: 0.55rem 0.8rem;
            margin-bottom: 0.45rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 0.6rem;
        }
        .zone-left {
            display: flex;
            flex-direction: column;
        }
        .zone-title {
            font-size: 0.83rem;
            font-weight: 700;
            color: #0F172A;
        }
        .zone-meta {
            font-size: 0.73rem;
            color: #64748B;
        }
        .zone-right {
            text-align: right;
        }
        .zone-val {
            font-size: 0.85rem;
            font-weight: 700;
            color: #0F172A;
            font-variant-numeric: tabular-nums;
        }
        .zone-pill {
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 700;
            padding: 0.1rem 0.42rem;
            border-radius: 5px;
            margin-top: 2px;
        }
        .zone-pill.pu { background: #EFF6FF; color: #0B4EA2; border: 1px solid #BFDBFE; }
        .zone-pill.do { background: #FFFBEB; color: #B45309; border: 1px solid #FDE68A; }

        /* Right inspector panel */
        .inspector-meta-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 0.5rem;
            padding-bottom: 0.75rem;
            border-bottom: 1px solid #F1F5F9;
            margin-bottom: 0.75rem;
        }
        .meta-cell-k {
            font-size: 0.72rem;
            color: #64748B;
        }
        .meta-cell-v {
            font-size: 0.82rem;
            font-weight: 700;
            color: #0F172A;
            margin-top: 1px;
        }
        .status-banner {
            background: #ECFDF5;
            border: 1px solid #A7F3D0;
            border-radius: 10px;
            padding: 0.75rem 0.9rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 0.75rem;
            margin-bottom: 0.7rem;
        }
        .status-banner-title {
            font-size: 0.88rem;
            font-weight: 700;
            color: #065F46;
        }
        .status-banner-sub {
            font-size: 0.76rem;
            color: #047857;
            margin-top: 2px;
        }
        .status-banner-pct {
            font-size: 1.35rem;
            font-weight: 800;
            color: #059669;
            font-variant-numeric: tabular-nums;
            white-space: nowrap;
        }
        .two-col-mini {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.55rem;
            margin-bottom: 0.75rem;
        }
        .subpanel-box {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 0.75rem 0.85rem;
            margin-bottom: 0.85rem;
        }
        .subpanel-title {
            font-size: 0.7rem;
            font-weight: 700;
            color: #64748B;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            margin-bottom: 0.55rem;
        }
        .pay-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.45rem;
            margin-bottom: 0.55rem;
        }
        .pay-tile {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            padding: 0.45rem 0.65rem;
        }
        .pay-tile-k {
            font-size: 0.72rem;
            color: #64748B;
        }
        .pay-tile-v {
            font-size: 0.92rem;
            font-weight: 700;
            color: #0F172A;
            font-variant-numeric: tabular-nums;
        }
        .pay-tile-s {
            font-size: 0.7rem;
            color: #0B4EA2;
            font-weight: 600;
        }
        .indicator-strip {
            background: #EFF6FF;
            border: 1px solid #DBEAFE;
            border-radius: 7px;
            padding: 0.42rem 0.65rem;
            font-size: 0.73rem;
            color: #1E40AF;
            font-weight: 600;
        }

        /* Progress-bar finding cards */
        .reason-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 9px;
            padding: 0.7rem 0.85rem;
            margin-bottom: 0.55rem;
        }
        .reason-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 0.5rem;
            margin-bottom: 0.25rem;
        }
        .reason-title {
            font-size: 0.83rem;
            font-weight: 700;
            color: #0F172A;
        }
        .reason-pct {
            font-size: 0.82rem;
            font-weight: 700;
            color: #0B4EA2;
            font-variant-numeric: tabular-nums;
        }
        .reason-desc {
            font-size: 0.76rem;
            color: #475569;
            line-height: 1.45;
            margin: 0 0 0.45rem 0;
        }
        .bar-track {
            width: 100%;
            height: 5px;
            background: #E2E8F0;
            border-radius: 999px;
            overflow: hidden;
        }
        .bar-fill {
            height: 100%;
            background: #0B4EA2;
            border-radius: 999px;
        }

        /* Clean white card wrappers via Streamlit container(border=True) */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0 !important;
            border-radius: 12px !important;
            padding: 0.9rem 1rem !important;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
        }
        </style>
        """
    )


@st.cache_data
def _read_csv_cached(path_str, mtime):
    return pd.read_csv(path_str)


def read_csv(name):
    path = DATA_DIR / name
    if not path.exists():
        return pd.DataFrame()
    return _read_csv_cached(str(path), path.stat().st_mtime)


def make_dummy():
    """Data sintetis 3 bulan hanya untuk preview UI, bukan hasil penelitian."""
    months = DEFAULT_MONTHS
    scales = [1.0, 1.03, 1.18]
    kpi_rows = []
    hourly, weekday, dist, pu, do, payment = [], [], [], [], [], []
    categories = ["0-2 mil", "2-4 mil", "4-6 mil", "6-8 mil", "8-10 mil", ">10 mil"]
    paytypes = ["Credit Card", "Other", "Cash", "Dispute", "No Charge"]

    for m, sc in zip(months, scales):
        total_m = int(3_250_000 * sc)
        kpi_rows.append(
            {
                "month_label": m,
                "total_trip": total_m,
                "avg_distance_miles": 5.4 + 0.1 * sc,
                "avg_duration_min": 14.5 + 0.4 * sc,
                "avg_fare": 18.0 + 0.3 * sc,
                "avg_total_amount": 26.8 + 0.4 * sc,
            }
        )
        base_hours = np.array(
            [8, 5, 4, 3, 3, 4, 9, 15, 20, 18, 17, 19, 21, 20, 19, 22, 25, 29, 31, 28, 23, 18, 14, 10]
        )
        counts = (base_hours / base_hours.sum() * total_m).astype(int)
        hourly += [{"month_label": m, "pickup_hour": h, "trip_count": int(v)} for h, v in enumerate(counts)]

        wd_n = int(total_m * 0.745)
        we_n = total_m - wd_n
        weekday += [
            {"month_label": m, "is_weekend": "Weekday", "trip_count": wd_n, "avg_distance_miles": 5.52, "avg_fare": 18.39},
            {"month_label": m, "is_weekend": "Weekend", "trip_count": we_n, "avg_distance_miles": 5.49, "avg_fare": 17.72},
        ]
        vals = [0.582, 0.227, 0.062, 0.031, 0.029, 0.069]
        dist += [{"month_label": m, "distance_category": c, "trip_count": int(v * total_m)} for c, v in zip(categories, vals)]
        for j in range(10):
            pu.append(
                {
                    "month_label": m,
                    "zone_id": [161, 237, 236, 132, 230, 186, 162, 142, 239, 163][j],
                    "trip_count": int((10 - j) * 18000 * sc),
                    "zone_type": "Pickup",
                }
            )
            do.append(
                {
                    "month_label": m,
                    "zone_id": [236, 237, 161, 230, 170, 142, 239, 162, 141, 68][j],
                    "trip_count": int((10 - j) * 16500 * sc),
                    "zone_type": "Drop-off",
                }
            )
        for label, share, fare, tot in zip(
            paytypes,
            [0.745, 0.127, 0.113, 0.011, 0.004],
            [17.85, 18.15, 18.01, 45.87, 18.47],
            [27.93, 23.16, 23.60, 51.92, 24.16],
        ):
            payment.append(
                {
                    "month_label": m,
                    "payment_label": label,
                    "trip_count": int(share * total_m),
                    "avg_fare": fare,
                    "avg_total_amount": tot,
                }
            )

    kpi_df = pd.DataFrame(kpi_rows)
    tot_all = kpi_df["total_trip"].sum()
    global_kpi = {
        "month_label": "Semua Bulan",
        "total_trip": int(tot_all),
        "avg_distance_miles": float((kpi_df["avg_distance_miles"] * kpi_df["total_trip"]).sum() / tot_all),
        "avg_duration_min": float((kpi_df["avg_duration_min"] * kpi_df["total_trip"]).sum() / tot_all),
        "avg_fare": float((kpi_df["avg_fare"] * kpi_df["total_trip"]).sum() / tot_all),
        "avg_total_amount": float((kpi_df["avg_total_amount"] * kpi_df["total_trip"]).sum() / tot_all),
    }
    kpi_df = pd.concat([pd.DataFrame([global_kpi]), kpi_df], ignore_index=True)

    return {
        "kpi": kpi_df,
        "trip_by_hour": pd.DataFrame(hourly),
        "weekday_vs_weekend": pd.DataFrame(weekday),
        "distance_dist": pd.DataFrame(dist),
        "top_pu_zones": pd.DataFrame(pu),
        "top_do_zones": pd.DataFrame(do),
        "payment_dist": pd.DataFrame(payment),
    }


def weighted_agg(df, group_col, avg_cols):
    """Gabungkan metrik lintas bulan menggunakan rata-rata tertimbang jumlah trip."""
    rows = []
    for key, grp in df.groupby(group_col, dropna=False):
        total = grp["trip_count"].sum()
        entry = {group_col: key, "trip_count": int(total)}
        for col in avg_cols:
            if col in grp.columns:
                entry[col] = float((grp[col] * grp["trip_count"]).sum() / total) if total else 0.0
        rows.append(entry)
    return pd.DataFrame(rows)


def fmt_int(value):
    return f"{int(round(value)):,}".replace(",", ".")


def fmt_dec(value, decimals=2):
    return f"{value:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def style_chart(fig, height=275):
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=12, t=14, b=8),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color=TEXT_DARK, size=11),
        showlegend=False,
        hoverlabel=dict(bgcolor="#0F172A", font_color="#FFFFFF", font_size=12),
    )
    fig.update_xaxes(showgrid=False, linecolor="#E2E8F0", tickfont=dict(color=TEXT_MUTED))
    fig.update_yaxes(gridcolor="#F1F5F9", zeroline=False, tickfont=dict(color=TEXT_MUTED))
    return fig


inject_css()

FILES = {
    "kpi": "kpi.csv",
    "trip_by_hour": "trip_by_hour.csv",
    "weekday_vs_weekend": "weekday_vs_weekend.csv",
    "distance_dist": "distance_dist.csv",
    "top_pu_zones": "top_pu_zones.csv",
    "top_do_zones": "top_do_zones.csv",
    "payment_dist": "payment_dist.csv",
}
data = {k: read_csv(v) for k, v in FILES.items()}
use_dummy = not all(not df.empty for df in data.values())
if use_dummy:
    data = make_dummy()

kpi_df = data["kpi"]
available_months = sorted([m for m in kpi_df["month_label"].dropna().unique() if m != "Semua Bulan"])
if not available_months:
    available_months = ["2025-01"]

if len(available_months) > 1:
    first_short = SHORT_MONTH_NAMES.get(available_months[0], available_months[0])
    last_short = SHORT_MONTH_NAMES.get(available_months[-1], available_months[-1])
    MONTH_NAMES["Semua Bulan"] = f"Semua Bulan ({first_short}–{last_short} 2025)"
    period_options = ["Semua Bulan"] + available_months
else:
    period_options = available_months

if "selected_period" not in st.session_state or st.session_state["selected_period"] not in period_options:
    st.session_state["selected_period"] = period_options[0]

selected = st.session_state["selected_period"]
period_label = MONTH_NAMES.get(selected, selected)

# --- Top Navigation Bar ---
status_cls = "warn" if use_dummy else "ok"
status_txt = "Mode Preview Dummy" if use_dummy else "Engine: Apache Spark • Batch ETL"
html_block(
    f"""
    <div class="topbar">
        <div class="brand-wrap">
            <div class="brand-icon">🚕</div>
            <div>
                <div class="brand-title">NYCTaxiAnalytics</div>
                <div class="brand-sub">YELLOW CAB TRIP DASHBOARD</div>
            </div>
        </div>
        <div class="topbar-right">
            <span class="pill-status {status_cls}">
                <span class="dot {status_cls}"></span>
                {html.escape(status_txt)}
            </span>
            <span class="pill-meta">Periode: {html.escape(period_label)}</span>
        </div>
    </div>
    """
)


def filter_month(df):
    if df.empty or "month_label" not in df.columns:
        return df.copy()
    if selected == "Semua Bulan":
        return df[df["month_label"].isin(available_months)].copy()
    return df[df["month_label"] == selected].copy()


def get_zone_df(df):
    if df.empty or "month_label" not in df.columns:
        return df.copy()
    if selected == "Semua Bulan":
        global_rows = df[df["month_label"] == "Semua Bulan"]
        if not global_rows.empty:
            return global_rows.copy()
        subset = df[df["month_label"].isin(available_months)]
        return subset.groupby("zone_id", as_index=False)["trip_count"].sum().nlargest(10, "trip_count")
    return df[df["month_label"] == selected].copy()


# Hitung metrik untuk periode aktif
if selected == "Semua Bulan":
    row = kpi_df[kpi_df["month_label"] == "Semua Bulan"]
    if row.empty:
        sub_kpi = kpi_df[kpi_df["month_label"].isin(available_months)]
        tot = sub_kpi["total_trip"].sum()
        row = pd.DataFrame(
            [
                {
                    "month_label": "Semua Bulan",
                    "total_trip": tot,
                    "avg_distance_miles": (sub_kpi["avg_distance_miles"] * sub_kpi["total_trip"]).sum() / tot,
                    "avg_duration_min": (sub_kpi["avg_duration_min"] * sub_kpi["total_trip"]).sum() / tot,
                    "avg_fare": (sub_kpi["avg_fare"] * sub_kpi["total_trip"]).sum() / tot,
                    "avg_total_amount": (sub_kpi["avg_total_amount"] * sub_kpi["total_trip"]).sum() / tot,
                }
            ]
        )
else:
    row = kpi_df[kpi_df["month_label"] == selected]

if row.empty:
    st.error("Data KPI untuk periode ini tidak ditemukan.")
    st.stop()
k = row.iloc[0]

hour = filter_month(data["trip_by_hour"])
if selected == "Semua Bulan" and not hour.empty:
    hour = hour.groupby("pickup_hour", as_index=False)["trip_count"].sum()

wd = filter_month(data["weekday_vs_weekend"])
if selected == "Semua Bulan" and not wd.empty:
    wd = weighted_agg(wd, "is_weekend", ["avg_distance_miles", "avg_fare"])

dist = filter_month(data["distance_dist"])
if selected == "Semua Bulan" and not dist.empty:
    dist = dist.groupby("distance_category", as_index=False)["trip_count"].sum()

pay = filter_month(data["payment_dist"])
if selected == "Semua Bulan" and not pay.empty:
    pay = weighted_agg(pay, "payment_label", ["avg_fare", "avg_total_amount"])

pu = get_zone_df(data["top_pu_zones"])
do = get_zone_df(data["top_do_zones"])

total_trip_val = int(k["total_trip"])
avg_total_amt = k["avg_total_amount"] if "avg_total_amount" in k and pd.notna(k["avg_total_amount"]) else k["avg_fare"]
avg_extras = max(float(avg_total_amt) - float(k["avg_fare"]), 0.0)

# --- 3-Column Workspace (Menyerupai format referensi) ---
col_left, col_mid, col_right = st.columns([0.82, 1.32, 1.18], gap="medium")

# ==================== KOLOM KIRI: Profil Dataset & KPI ====================
with col_left:
    with st.container(border=True):
        html_block(
            f"""
            <div class="profile-banner">
                <div class="avatar-circle">🚕</div>
                <div class="code-pill">NYC-TLC-2025</div>
                <div class="profile-name">Yellow Taxi NYC</div>
                <div class="profile-role">{html.escape(period_label)}</div>
            </div>
            <div class="mini-stat-box">
                <div class="mini-stat-label">Total Perjalanan Valid</div>
                <div class="mini-stat-val">{fmt_int(total_trip_val)}</div>
                <div class="mini-stat-sub">Setelah cleaning &amp; filter durasi</div>
            </div>
            <div class="mini-stat-box">
                <div class="mini-stat-label">Rata-rata Total Biaya</div>
                <div class="mini-stat-val">${fmt_dec(avg_total_amt)}</div>
                <div class="mini-stat-sub">Tarif dasar ${fmt_dec(k['avg_fare'])} + biaya tambahan</div>
            </div>
            <div class="kv-list">
                <div class="kv-row">
                    <span class="kv-k">Rata-rata Jarak</span>
                    <span class="kv-v">{fmt_dec(k['avg_distance_miles'])} mil</span>
                </div>
                <div class="kv-row">
                    <span class="kv-k">Rata-rata Durasi</span>
                    <span class="kv-v">{fmt_dec(k['avg_duration_min'], 1)} menit</span>
                </div>
                <div class="kv-row">
                    <span class="kv-k">Tarif Dasar</span>
                    <span class="kv-v">${fmt_dec(k['avg_fare'])}</span>
                </div>
                <div class="kv-row">
                    <span class="kv-k">Sumber Data</span>
                    <span class="kv-v">NYC TLC Parquet</span>
                </div>
                <div class="kv-row">
                    <span class="kv-k">Status Pipeline</span>
                    <span class="kv-badge">{"Dummy Preview" if use_dummy else "Terverifikasi — Batch"}</span>
                </div>
                <div class="kv-row">
                    <span class="kv-k">Tim Proyek</span>
                    <span class="kv-v">Nabila · Ghina · Tesa</span>
                </div>
            </div>
            """
        )

        st.markdown("<div style='height:0.35rem'></div>", unsafe_allow_html=True)
        new_period = st.selectbox(
            "Pilih Periode Data",
            period_options,
            index=period_options.index(selected),
            format_func=lambda m: MONTH_NAMES.get(m, m),
        )
        if new_period != selected:
            st.session_state["selected_period"] = new_period
            st.rerun()

# ==================== KOLOM TENGAH: Eksplorasi & Top Zona ====================
with col_mid:
    with st.container(border=True):
        html_block(
            f"""
            <div class="card-head">
                <div class="card-title">Eksplorasi Pola Perjalanan</div>
            </div>
            <div class="card-sub">Pilih dimensi analisis untuk meninjau distribusi mobilitas periode {html.escape(period_label)}.</div>
            """
        )
        view_options = ["Pola Jam", "Distribusi Jarak", "Weekday vs Weekend"]
        if len(available_months) > 1:
            view_options.append("Tren Bulanan")
        active_view = st.segmented_control(
            "Dimensi Analisis",
            view_options,
            default="Pola Jam",
            label_visibility="collapsed",
        )
        if active_view is None:
            active_view = "Pola Jam"

        if active_view == "Pola Jam":
            h_range = st.slider("Sorot Rentang Jam Pickup", 0, 23, (0, 23), format="%02d:00")
            if not hour.empty:
                hour = hour.sort_values("pickup_hour")
                sub_hour = hour[(hour["pickup_hour"] >= h_range[0]) & (hour["pickup_hour"] <= h_range[1])]
                in_colors = [
                    PRIMARY_BLUE if (h_range[0] <= int(h) <= h_range[1]) else "#CBD5E1"
                    for h in hour["pickup_hour"]
                ]
                fig_h = go.Figure(
                    go.Bar(
                        x=hour["pickup_hour"],
                        y=hour["trip_count"],
                        marker_color=in_colors,
                        hovertemplate="Pukul %{x:02d}.00<br>Jumlah trip: <b>%{y:,}</b><extra></extra>",
                    )
                )
                fig_h.update_xaxes(dtick=2, tickformat="02d", title_text="Jam Pickup")
                fig_h.update_yaxes(title_text="Jumlah Trip")
                style_chart(fig_h, height=245)
                st.plotly_chart(fig_h, width="stretch", config={"displayModeBar": False})
                if not sub_hour.empty:
                    sub_sum = int(sub_hour["trip_count"].sum())
                    sub_pct = sub_sum / max(int(hour["trip_count"].sum()), 1) * 100
                    sub_peak = sub_hour.loc[sub_hour["trip_count"].idxmax()]
                    st.caption(
                        f"Rentang {h_range[0]:02d}.00–{h_range[1]:02d}.00 mencakup {fmt_int(sub_sum)} trip "
                        f"({sub_pct:.1f}%), dengan puncak pada pukul {int(sub_peak['pickup_hour']):02d}.00 "
                        f"({fmt_int(sub_peak['trip_count'])} trip)."
                    )
            else:
                st.info("Data volume per jam belum tersedia.")

        elif active_view == "Distribusi Jarak":
            if not dist.empty:
                order = ["0-2 mil", "2-4 mil", "4-6 mil", "6-8 mil", "8-10 mil", ">10 mil"]
                dist["distance_category"] = pd.Categorical(dist["distance_category"], order, ordered=True)
                dist = dist.sort_values("distance_category")
                dist_tot = dist["trip_count"].sum()
                dist["pct"] = dist["trip_count"] / dist_tot * 100
                dom_cat = dist.loc[dist["trip_count"].idxmax(), "distance_category"]
                d_colors = [PRIMARY_BLUE if c == dom_cat else "#93C5FD" for c in dist["distance_category"]]

                fig_d = go.Figure(
                    go.Bar(
                        x=dist["distance_category"],
                        y=dist["trip_count"],
                        marker_color=d_colors,
                        text=[f"{p:.1f}%" for p in dist["pct"]],
                        textposition="outside",
                        cliponaxis=False,
                        hovertemplate="Jarak %{x}<br>Jumlah trip: <b>%{y:,}</b><extra></extra>",
                    )
                )
                fig_d.update_xaxes(title_text="Kategori Jarak")
                fig_d.update_yaxes(title_text="Jumlah Trip", range=[0, dist["trip_count"].max() * 1.18])
                style_chart(fig_d, height=285)
                st.plotly_chart(fig_d, width="stretch", config={"displayModeBar": False})
                dom_row = dist.loc[dist["trip_count"].idxmax()]
                st.caption(
                    f"Kategori jarak terbanyak adalah {dom_row['distance_category']} sebanyak "
                    f"{fmt_int(dom_row['trip_count'])} trip ({dom_row['pct']:.1f}% dari total)."
                )
            else:
                st.info("Data distribusi jarak belum tersedia.")

        elif active_view == "Weekday vs Weekend":
            if not wd.empty:
                wd_tot = wd["trip_count"].sum()
                wd["pct"] = wd["trip_count"] / wd_tot * 100
                w_colors = [PRIMARY_BLUE if g == "Weekday" else TAXI_AMBER for g in wd["is_weekend"]]
                fig_w = go.Figure(
                    go.Bar(
                        x=wd["is_weekend"],
                        y=wd["trip_count"],
                        marker_color=w_colors,
                        text=[f"{fmt_int(n)} ({p:.1f}%)" for n, p in zip(wd["trip_count"], wd["pct"])],
                        textposition="outside",
                        cliponaxis=False,
                        hovertemplate="%{x}<br>Jumlah trip: <b>%{y:,}</b><extra></extra>",
                    )
                )
                fig_w.update_xaxes(title_text="")
                fig_w.update_yaxes(title_text="Jumlah Trip", range=[0, wd["trip_count"].max() * 1.2])
                style_chart(fig_w, height=285)
                st.plotly_chart(fig_w, width="stretch", config={"displayModeBar": False})
                st.caption("Perbandingan total volume trip antara hari kerja (Senin–Jumat) dan akhir pekan (Sabtu–Minggu).")
            else:
                st.info("Data Weekday vs Weekend belum tersedia.")

        elif active_view == "Tren Bulanan":
            monthly_kpi = kpi_df[kpi_df["month_label"].isin(available_months)].sort_values("month_label").copy()
            monthly_kpi["bulan_nama"] = monthly_kpi["month_label"].map(lambda m: SHORT_MONTH_NAMES.get(m, m))
            m_colors = [
                TAXI_AMBER if (selected != "Semua Bulan" and m == selected) else PRIMARY_BLUE
                for m in monthly_kpi["month_label"]
            ]
            fig_m = go.Figure(
                go.Bar(
                    x=monthly_kpi["bulan_nama"],
                    y=monthly_kpi["total_trip"],
                    marker_color=m_colors,
                    text=[fmt_int(v) for v in monthly_kpi["total_trip"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="%{x}<br>Total trip: <b>%{y:,}</b><extra></extra>",
                )
            )
            fig_m.update_xaxes(title_text="Bulan (2025)")
            fig_m.update_yaxes(title_text="Jumlah Trip", range=[0, monthly_kpi["total_trip"].max() * 1.2])
            style_chart(fig_m, height=285)
            st.plotly_chart(fig_m, width="stretch", config={"displayModeBar": False})
            st.caption("Perbandingan volume perjalanan antar bulan pada rentang Januari–Maret 2025.")

    # Bottom Middle Card: Top Zones List (gaya Riwayat Transaksi)
    with st.container(border=True):
        z_head_l, z_head_r = st.columns([1.0, 1.25])
        with z_head_l:
            html_block('<div class="card-title">Zona Terpadat NYC</div>')
        with z_head_r:
            zone_mode = st.segmented_control(
                "Tipe Zona",
                ["Pickup", "Drop-off"],
                default="Pickup",
                label_visibility="collapsed",
            )
        if zone_mode is None:
            zone_mode = "Pickup"

        active_zone_df = pu if zone_mode == "Pickup" else do
        if not active_zone_df.empty:
            z_top = active_zone_df.sort_values("trip_count", ascending=False).head(5).copy()
            pill_cls = "pu" if zone_mode == "Pickup" else "do"
            rows_html = []
            for idx, (_, zr) in enumerate(z_top.iterrows(), start=1):
                z_pct = zr["trip_count"] / max(total_trip_val, 1) * 100
                rows_html.append(
                    f"""
                    <div class="zone-row">
                        <div class="zone-left">
                            <span class="zone-title">Zona #{int(zr['zone_id'])} · {zone_mode}</span>
                            <span class="zone-meta">Peringkat #{idx} · TLC LocationID</span>
                        </div>
                        <div class="zone-right">
                            <div class="zone-val">{fmt_int(zr['trip_count'])} trip</div>
                            <span class="zone-pill {pill_cls}">{z_pct:.1f}% total</span>
                        </div>
                    </div>
                    """
                )
            html_block("".join(rows_html))
        else:
            st.info("Data zona belum tersedia.")

# ==================== KOLOM KANAN: Inspector Analitik & Insight ====================
with col_right:
    with st.container(border=True):
        peak_h_str = "-"
        peak_h_cnt = 0
        low_h_str = "-"
        low_h_cnt = 0
        if not hour.empty:
            pk = hour.loc[hour["trip_count"].idxmax()]
            lw = hour.loc[hour["trip_count"].idxmin()]
            peak_h_str = f"{int(pk['pickup_hour']):02d}:00"
            peak_h_cnt = int(pk["trip_count"])
            low_h_str = f"{int(lw['pickup_hour']):02d}:00"
            low_h_cnt = int(lw["trip_count"])

        dom_dist_str = "-"
        dom_dist_pct = 0.0
        dom_dist_cnt = 0
        if not dist.empty:
            dd = dist.loc[dist["trip_count"].idxmax()]
            dom_dist_str = str(dd["distance_category"])
            dom_dist_cnt = int(dd["trip_count"])
            dom_dist_pct = dom_dist_cnt / max(int(dist["trip_count"].sum()), 1) * 100

        top_pay_str = "-"
        top_pay_pct = 0.0
        top_pay_tot = 0.0
        if not pay.empty:
            pp = pay.loc[pay["trip_count"].idxmax()]
            top_pay_str = str(pp["payment_label"])
            top_pay_pct = float(pp["trip_count"]) / max(int(pay["trip_count"].sum()), 1) * 100
            top_pay_tot = float(pp["avg_total_amount"])

        wd_row = wd[wd["is_weekend"] == "Weekday"].iloc[0] if not wd.empty and not wd[wd["is_weekend"] == "Weekday"].empty else None
        we_row = wd[wd["is_weekend"] == "Weekend"].iloc[0] if not wd.empty and not wd[wd["is_weekend"] == "Weekend"].empty else None
        wd_total_sum = max(int(wd["trip_count"].sum()), 1) if not wd.empty else 1
        wd_pct = (int(wd_row["trip_count"]) / wd_total_sum * 100) if wd_row is not None else 0.0

        # Payment 2x2 tiles
        pay_sorted = pay.sort_values("trip_count", ascending=False).head(4) if not pay.empty else pd.DataFrame()
        pay_tot_sum = max(int(pay["trip_count"].sum()), 1) if not pay.empty else 1
        pay_tiles_html = []
        for _, pr in pay_sorted.iterrows():
            p_share = float(pr["trip_count"]) / pay_tot_sum * 100
            pay_tiles_html.append(
                f"""
                <div class="pay-tile">
                    <div class="pay-tile-k">{html.escape(str(pr['payment_label']))}</div>
                    <div class="pay-tile-v">{p_share:.1f}% <span class="pay-tile-s">· ${fmt_dec(pr['avg_total_amount'])}</span></div>
                </div>
                """
            )

        wd_val_txt = fmt_int(wd_row["trip_count"]) if wd_row is not None else "-"
        wd_sub_txt = f"Jarak {fmt_dec(wd_row['avg_distance_miles'])} mil · Tarif ${fmt_dec(wd_row['avg_fare'])}" if wd_row is not None else "-"
        we_val_txt = fmt_int(we_row["trip_count"]) if we_row is not None else "-"
        we_sub_txt = f"Jarak {fmt_dec(we_row['avg_distance_miles'])} mil · Tarif ${fmt_dec(we_row['avg_fare'])}" if we_row is not None else "-"

        top_pu_zone = f"#{int(pu.sort_values('trip_count', ascending=False).iloc[0]['zone_id'])}" if not pu.empty else "-"
        top_do_zone = f"#{int(do.sort_values('trip_count', ascending=False).iloc[0]['zone_id'])}" if not do.empty else "-"
        ratio_hl = peak_h_cnt / max(low_h_cnt, 1)

        html_block(
            f"""
            <div class="card-head" style="margin-bottom:0.55rem;">
                <div class="card-title">Analytics Inspector</div>
                <span style="font-size:0.76rem;color:#64748B;font-variant-numeric:tabular-nums;">{fmt_int(total_trip_val)} trip</span>
            </div>
            <div class="inspector-meta-grid">
                <div>
                    <div class="meta-cell-k">Jam Puncak</div>
                    <div class="meta-cell-v">{html.escape(peak_h_str)}</div>
                </div>
                <div>
                    <div class="meta-cell-k">Jarak Dominan</div>
                    <div class="meta-cell-v">{html.escape(dom_dist_str)}</div>
                </div>
                <div>
                    <div class="meta-cell-k">Zona Terpadat</div>
                    <div class="meta-cell-v">PU {top_pu_zone} / DO {top_do_zone}</div>
                </div>
            </div>

            <div class="status-banner">
                <div>
                    <div class="status-banner-title">Pola Utama Terdeteksi ({html.escape(top_pay_str)})</div>
                    <div class="status-banner-sub">Dominasi transaksi non-tunai &amp; aktivitas hari kerja periode {html.escape(period_label)}.</div>
                </div>
                <div class="status-banner-pct">{top_pay_pct:.1f}%</div>
            </div>

            <div class="two-col-mini">
                <div class="mini-stat-box" style="margin-bottom:0;">
                    <div class="mini-stat-label">Volume Weekday</div>
                    <div class="mini-stat-val" style="font-size:1.05rem;">{wd_val_txt}</div>
                    <div class="mini-stat-sub">{wd_sub_txt}</div>
                </div>
                <div class="mini-stat-box" style="margin-bottom:0;">
                    <div class="mini-stat-label">Volume Weekend</div>
                    <div class="mini-stat-val" style="font-size:1.05rem;">{we_val_txt}</div>
                    <div class="mini-stat-sub">{we_sub_txt}</div>
                </div>
            </div>

            <div class="subpanel-box">
                <div class="subpanel-title">DISTRIBUSI PEMBAYARAN &amp; RATA-RATA TOTAL BAYAR</div>
                <div class="pay-grid">
                    {''.join(pay_tiles_html)}
                </div>
                <div class="indicator-strip">
                    Ringkasan Biaya: Tarif Dasar ${fmt_dec(k['avg_fare'])} · Ekstra/Tip/Tol ${fmt_dec(avg_extras)} · Total ${fmt_dec(avg_total_amt)}
                </div>
            </div>

            <div class="subpanel-title" style="margin-bottom:0.45rem;">TEMUAN UTAMA POLA PERJALANAN</div>

            <div class="reason-card">
                <div class="reason-top">
                    <span class="reason-title">Aktivitas Terkonsentrasi di Hari Kerja</span>
                    <span class="reason-pct">{wd_pct:.1f}%</span>
                </div>
                <p class="reason-desc">
                    Sebanyak {wd_val_txt} trip terjadi pada Weekday dengan puncak pukul {peak_h_str} ({fmt_int(peak_h_cnt)} trip), sekitar {ratio_hl:.1f}× lebih ramai dibanding pukul {low_h_str}.
                </p>
                <div class="bar-track"><div class="bar-fill" style="width:{min(wd_pct, 100):.1f}%;"></div></div>
            </div>

            <div class="reason-card">
                <div class="reason-top">
                    <span class="reason-title">Dominasi Pembayaran {html.escape(top_pay_str)}</span>
                    <span class="reason-pct">{top_pay_pct:.1f}%</span>
                </div>
                <p class="reason-desc">
                    Metode {html.escape(top_pay_str)} paling banyak dipilih penumpang dengan rata-rata total biaya ${fmt_dec(top_pay_tot)} per perjalanan.
                </p>
                <div class="bar-track"><div class="bar-fill" style="width:{min(top_pay_pct, 100):.1f}%;"></div></div>
            </div>

            <div class="reason-card" style="margin-bottom:0;">
                <div class="reason-top">
                    <span class="reason-title">Perjalanan Jarak Pendek ({html.escape(dom_dist_str)})</span>
                    <span class="reason-pct">{dom_dist_pct:.1f}%</span>
                </div>
                <p class="reason-desc">
                    Tercatat {fmt_int(dom_dist_cnt)} trip berada pada rentang {html.escape(dom_dist_str)}, mencerminkan mobilitas cepat antar zona padat seperti {top_pu_zone} dan {top_do_zone}.
                </p>
                <div class="bar-track"><div class="bar-fill" style="width:{min(dom_dist_pct, 100):.1f}%;"></div></div>
            </div>
            """
        )

# ==================== BAGIAN BAWAH: Seluruh Grafik & Tabel Lengkap ====================
html_block(
    f"""
    <div style="margin-top:1.1rem;margin-bottom:0.65rem;">
        <div style="font-size:1.05rem;font-weight:700;color:#0F172A;">Detail Grafik &amp; Tabel Agregasi ({html.escape(period_label)})</div>
        <div style="font-size:0.82rem;color:#64748B;">Seluruh visualisasi distribusi jarak, pembayaran, Top 10 zona, dan perbandingan antar bulan ditampilkan lengkap di bawah ini.</div>
    </div>
    """
)

det_col1, det_col2 = st.columns(2, gap="medium")
with det_col1:
    with st.container(border=True):
        html_block('<div class="card-title">Distribusi Kategori Jarak Perjalanan</div>')
        if not dist.empty:
            order = ["0-2 mil", "2-4 mil", "4-6 mil", "6-8 mil", "8-10 mil", ">10 mil"]
            dist_all = dist.copy()
            dist_all["distance_category"] = pd.Categorical(dist_all["distance_category"], order, ordered=True)
            dist_all = dist_all.sort_values("distance_category")
            dist_all["pct"] = dist_all["trip_count"] / max(dist_all["trip_count"].sum(), 1) * 100
            max_cat = dist_all.loc[dist_all["trip_count"].idxmax(), "distance_category"]
            d_cols = [PRIMARY_BLUE if c == max_cat else "#93C5FD" for c in dist_all["distance_category"]]
            fig_da = go.Figure(
                go.Bar(
                    x=dist_all["distance_category"],
                    y=dist_all["trip_count"],
                    marker_color=d_cols,
                    text=[f"{p:.1f}%" for p in dist_all["pct"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="Jarak %{x}<br>Jumlah trip: <b>%{y:,}</b><extra></extra>",
                )
            )
            fig_da.update_xaxes(title_text="Rentang Jarak")
            fig_da.update_yaxes(title_text="Jumlah Trip", range=[0, dist_all["trip_count"].max() * 1.18])
            style_chart(fig_da, height=270)
            st.plotly_chart(fig_da, width="stretch", config={"displayModeBar": False})

with det_col2:
    with st.container(border=True):
        html_block('<div class="card-title">Proporsi Metode Pembayaran &amp; Tarif</div>')
        if not pay.empty:
            pay_all = pay.sort_values("trip_count", ascending=True).copy()
            pay_all["pct"] = pay_all["trip_count"] / max(pay_all["trip_count"].sum(), 1) * 100
            top_p = pay_all.loc[pay_all["trip_count"].idxmax(), "payment_label"]
            p_cols = [PRIMARY_BLUE if lbl == top_p else "#94A3B8" for lbl in pay_all["payment_label"]]
            fig_pa = go.Figure(
                go.Bar(
                    x=pay_all["trip_count"],
                    y=pay_all["payment_label"],
                    orientation="h",
                    marker_color=p_cols,
                    text=[f" {p:.1f}%" for p in pay_all["pct"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="%{y}<br>Jumlah trip: <b>%{x:,}</b><extra></extra>",
                )
            )
            fig_pa.update_xaxes(title_text="Jumlah Trip", range=[0, pay_all["trip_count"].max() * 1.25])
            fig_pa.update_yaxes(title_text="")
            style_chart(fig_pa, height=270)
            st.plotly_chart(fig_pa, width="stretch", config={"displayModeBar": False})

zone_c1, zone_c2 = st.columns(2, gap="medium")
with zone_c1:
    with st.container(border=True):
        html_block('<div class="card-title">Top 10 Zona Penjemputan (Pickup)</div>')
        if not pu.empty:
            pu_g = pu.sort_values("trip_count", ascending=True).copy()
            pu_g["label"] = "Zona #" + pu_g["zone_id"].astype(str)
            fig_pu_g = go.Figure(
                go.Bar(
                    x=pu_g["trip_count"],
                    y=pu_g["label"],
                    orientation="h",
                    marker_color=PRIMARY_BLUE,
                    text=[f" {fmt_int(v)}" for v in pu_g["trip_count"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="%{y}<br>Pickup: <b>%{x:,}</b> trip<extra></extra>",
                )
            )
            fig_pu_g.update_xaxes(title_text="Jumlah Trip", range=[0, pu_g["trip_count"].max() * 1.24])
            fig_pu_g.update_yaxes(title_text="")
            style_chart(fig_pu_g, height=300)
            st.plotly_chart(fig_pu_g, width="stretch", config={"displayModeBar": False})

with zone_c2:
    with st.container(border=True):
        html_block('<div class="card-title">Top 10 Zona Tujuan (Drop-off)</div>')
        if not do.empty:
            do_g = do.sort_values("trip_count", ascending=True).copy()
            do_g["label"] = "Zona #" + do_g["zone_id"].astype(str)
            fig_do_g = go.Figure(
                go.Bar(
                    x=do_g["trip_count"],
                    y=do_g["label"],
                    orientation="h",
                    marker_color=TAXI_AMBER,
                    text=[f" {fmt_int(v)}" for v in do_g["trip_count"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="%{y}<br>Drop-off: <b>%{x:,}</b> trip<extra></extra>",
                )
            )
            fig_do_g.update_xaxes(title_text="Jumlah Trip", range=[0, do_g["trip_count"].max() * 1.24])
            fig_do_g.update_yaxes(title_text="")
            style_chart(fig_do_g, height=300)
            st.plotly_chart(fig_do_g, width="stretch", config={"displayModeBar": False})

if len(available_months) > 1:
    m_c1, m_c2 = st.columns([1.05, 1.15], gap="medium")
    monthly_kpi = kpi_df[kpi_df["month_label"].isin(available_months)].sort_values("month_label").copy()
    monthly_kpi["bulan_nama"] = monthly_kpi["month_label"].map(lambda m: MONTH_NAMES.get(m, m))
    with m_c1:
        with st.container(border=True):
            html_block('<div class="card-title">Perbandingan Volume per Bulan (Januari–Maret 2025)</div>')
            m_cols = [
                TAXI_AMBER if (selected != "Semua Bulan" and m == selected) else PRIMARY_BLUE
                for m in monthly_kpi["month_label"]
            ]
            fig_mc = go.Figure(
                go.Bar(
                    x=monthly_kpi["bulan_nama"],
                    y=monthly_kpi["total_trip"],
                    marker_color=m_cols,
                    text=[fmt_int(v) for v in monthly_kpi["total_trip"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="%{x}<br>Total trip: <b>%{y:,}</b><extra></extra>",
                )
            )
            fig_mc.update_xaxes(title_text="")
            fig_mc.update_yaxes(title_text="Jumlah Trip", range=[0, monthly_kpi["total_trip"].max() * 1.2])
            style_chart(fig_mc, height=250)
            st.plotly_chart(fig_mc, width="stretch", config={"displayModeBar": False})
    with m_c2:
        with st.container(border=True):
            html_block('<div class="card-title">Tabel Ringkasan Metrik per Bulan</div>')
            m_tbl = monthly_kpi[
                ["bulan_nama", "total_trip", "avg_distance_miles", "avg_duration_min", "avg_fare", "avg_total_amount"]
            ].copy()
            m_tbl.columns = ["Bulan", "Total Trip", "Jarak (mil)", "Durasi (mnt)", "Tarif Dasar", "Total Bayar"]
            m_tbl["Total Trip"] = m_tbl["Total Trip"].map(fmt_int)
            m_tbl["Jarak (mil)"] = m_tbl["Jarak (mil)"].map(lambda v: f"{v:.2f}")
            m_tbl["Durasi (mnt)"] = m_tbl["Durasi (mnt)"].map(lambda v: f"{v:.1f}")
            m_tbl["Tarif Dasar"] = m_tbl["Tarif Dasar"].map(lambda v: f"${v:.2f}")
            m_tbl["Total Bayar"] = m_tbl["Total Bayar"].map(lambda v: f"${v:.2f}")
            st.dataframe(m_tbl, hide_index=True, width="stretch")
