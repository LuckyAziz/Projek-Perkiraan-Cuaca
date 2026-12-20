import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ==========================================
# Konfigurasi Halaman
# ==========================================
st.set_page_config(
    page_title="Prediksi Cuaca Jebres — ML vs BMKG",
    page_icon="🌦️",
    layout="wide"
)

st.title("🌦️ Prediksi Cuaca Jangka Pendek — Kelurahan Jebres, Surakarta")
st.markdown(
    "Dashboard perbandingan performa model **Random Forest** terhadap prakiraan resmi **BMKG** "
    "dan data historis **Open-Meteo** (Proyek UAS Kecerdasan Buatan)."
)

# ==========================================
# Load Data dari GitHub / Lokal
# ==========================================
@st.cache_data
def load_csv(path):
    return pd.read_csv(path)

# Gunakan path relatif (berfungsi saat dijalankan dari root repo)
# Jika dijalankan di luar repo, ganti dengan URL raw.githubusercontent.com kalian
try:
    df_forecast = load_csv("data/jebres_forecast.csv")
    df_vs_suhu = load_csv("notebooks/hasil_vs_bmkg_suhu.csv")
    df_vs_hujan = load_csv("notebooks/hasil_vs_bmkg_hujan.csv")
    df_hist_suhu = load_csv("notebooks/hasil_uji_historis_suhu.csv")
    df_hist_hujan = load_csv("notebooks/hasil_uji_historis_hujan.csv")
    df_boot = load_csv("notebooks/hasil_bootstrap.csv")
except Exception as e:
    st.error(
        f"Gagal memuat file CSV. Pastikan aplikasi dijalankan dari root repository "
        f"dan file data tersedia. Detail: {e}"
    )
    st.stop()

# ==========================================
# Navigasi Tab
# ==========================================
tab1, tab2, tab3, tab4 = st.tabs([
    "📍 Prakiraan BMKG Terbaru",
    "🌡️ Evaluasi Suhu (RF vs BMKG)",
    "🌧️ Evaluasi Hujan (RF vs BMKG)",
    "📊 Uji Statistik (Bootstrap)"
])

# ------------------------------------------
# TAB 1: Prakiraan BMKG Terbaru
# ------------------------------------------
with tab1:
    st.subheader("Data Prakiraan Cuaca BMKG (3 Kelurahan)")
    daftar_desa = df_forecast["desa"].dropna().unique().tolist()
    pilihan_desa = st.selectbox("Pilih Kelurahan:", daftar_desa)

    df_desa = df_forecast[df_forecast["desa"] == pilihan_desa].copy()
    if "local_datetime" in df_desa.columns:
        df_desa["local_datetime"] = pd.to_datetime(df_desa["local_datetime"])
        df_desa = df_desa.sort_values("local_datetime")

    col1, col2, col3 = st.columns(3)
    if not df_desa.empty:
        terbaru = df_desa.iloc[-1]
        col1.metric("Suhu Terakhir (°C)", f"{terbaru.get('t', '-')} °C")
        col2.metric("Kelembapan (%)", f"{terbaru.get('hu', '-')} %")
        col3.metric("Deskripsi Cuaca", f"{terbaru.get('weather_desc', '-')}")

    st.markdown("#### Tren Suhu Prakiraan (°C)")
    if "local_datetime" in df_desa.columns and "t" in df_desa.columns:
        st.line_chart(df_desa.set_index("local_datetime")["t"].tail(40))

    with st.expander("Lihat Tabel Data Mentah"):
        st.dataframe(df_desa.tail(30), use_container_width=True)

# ------------------------------------------
# TAB 2: Evaluasi Suhu (RF vs BMKG)
# ------------------------------------------
with tab2:
    st.subheader("Perbandingan Prediksi Suhu: Random Forest vs BMKG (MAE °C)")
    st.caption("Nilai Mean Absolute Error (MAE) yang **lebih kecil** menunjukkan prediksi lebih akurat.")

    leads = [3, 6, 24]
    x = np.arange(len(leads))
    width = 0.2
    metode_suhu = [
        ("Random Forest", "#1f77b4"),
        ("BMKG terkoreksi bias", "#ff7f0e"),
        ("BMKG", "#d62728"),
        ("Persistensi", "#7f7f7f"),
    ]

    fig, ax = plt.subplots(figsize=(9, 4.5))
    for i, (m, color) in enumerate(metode_suhu):
        vals = [df_vs_suhu[(df_vs_suhu["lead_jam"] == l) & (df_vs_suhu["metode"] == m)]["MAE"].values[0] for l in leads]
        bars = ax.bar(x + (i - 1.5) * width, vals, width, label=m, color=color, zorder=3)
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{h:.2f}", xy=(bar.get_x() + bar.get_width() / 2, h),
                        xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)

    ax.set_xticks(x)
    ax.set_xticklabels(["3 Jam (n=33)", "6 Jam (n=54)", "24 Jam (n=77)"])
    ax.set_ylabel("MAE (°C)")
    ax.grid(axis="y", linestyle="--", alpha=0.5, zorder=0)
    ax.legend()
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    st.pyplot(fig)

    st.dataframe(df_vs_suhu, use_container_width=True)

    st.markdown("#### Hasil Uji pada Data Historis (Open-Meteo)")
    st.dataframe(df_hist_suhu, use_container_width=True)

# ------------------------------------------
# TAB 3: Evaluasi Hujan (RF vs BMKG)
# ------------------------------------------
with tab3:
    st.subheader("Perbandingan Prediksi Hujan: Random Forest vs BMKG (F1-Score)")
    st.caption("Nilai F1-Score yang **lebih besar** menunjukkan keseimbangan Precision & Recall lebih baik.")

    metode_hujan = [
        ("Persistensi", "#7f7f7f"),
        ("Random Forest", "#1f77b4"),
        ("BMKG (dari tp)", "#2ca02c"),
        ("BMKG (dari deskripsi)", "#ff7f0e"),
    ]

    fig2, ax2 = plt.subplots(figsize=(9, 4.5))
    for i, (m, color) in enumerate(metode_hujan):
        vals = [df_vs_hujan[(df_vs_hujan["lead_jam"] == l) & (df_vs_hujan["metode"] == m)]["F1"].values[0] for l in leads]
        bars = ax2.bar(x + (i - 1.5) * width, vals, width, label=m, color=color, zorder=3)
        for bar in bars:
            h = bar.get_height()
            ax2.annotate(f"{h:.3f}", xy=(bar.get_x() + bar.get_width() / 2, h),
                         xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)

    ax2.set_xticks(x)
    ax2.set_xticklabels(["3 Jam (n=33)", "6 Jam (n=54)", "24 Jam (n=77)"])
    ax2.set_ylabel("F1-Score")
    ax2.set_ylim(0, 0.90)
    ax2.grid(axis="y", linestyle="--", alpha=0.5, zorder=0)
    ax2.legend()
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    st.pyplot(fig2)

    st.dataframe(df_vs_hujan, use_container_width=True)

    st.markdown("#### Hasil Uji pada Data Historis (Open-Meteo)")
    st.dataframe(df_hist_hujan, use_container_width=True)

# ------------------------------------------
# TAB 4: Uji Signifikansi Bootstrap
# ------------------------------------------
with tab4:
    st.subheader("Uji Signifikansi Statistik (Bootstrap CI 95%)")
    st.info(
        "**Kesimpulan Utama:**\n"
        "- **Suhu (MAE):** Interval kepercayaan 95% seluruhnya positif (di atas 0) → **Random Forest terbukti secara statistik lebih baik** daripada BMKG.\n"
        "- **Hujan (F1):** Interval kepercayaan 95% seluruhnya melewati angka 0 → Performa **setara / tidak dapat dibedakan secara statistik**."
    )
    st.dataframe(df_boot, use_container_width=True)

st.markdown("---")
st.caption("Atribusi: Data prakiraan bersumber dari BMKG | Data historis pembanding bersumber dari Open-Meteo.")
