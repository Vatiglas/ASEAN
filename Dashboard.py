import streamlit as st
import pandas as pd
import plotly.express as px
import os

# --- 1. KONFIGURASI HALAMAN ---
st.set_page_config(page_title="AIM ASEAN Analytics", layout="wide", page_icon="📊")

# --- 2. CUSTOM CSS (Transparan & Aman dari Dark Mode) ---
st.markdown("""
    <style>
    /* Background Utama Dashboard */
    .main { background-color: #f0f2f6; }
    
    /* Metrik: Hapus box putih dan buat transparan */
    [data-testid="stMetric"] {
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 0px !important;
    }
    
    /* Warna Teks Metric agar selalu terlihat jelas */
    [data-testid="stMetricLabel"] { color: #555555 !important; font-weight: 600 !important; font-size: 16px !important;}
    [data-testid="stMetricValue"] { color: #1E3A8A !important; font-weight: bold !important; }

    /* Container untuk Chart (Dibuat transparan dan tanpa box) */
    .chart-card {
        background-color: transparent;
        margin-bottom: 20px;
        display: flex;
        flex-direction: column;
        align-items: center;
    }
    
    /* Judul Dashboard */
    h1 { color: #1E3A8A; font-family: 'Segoe UI', sans-serif; font-weight: 800; }
    h3 { color: #333333; margin-bottom: 15px; }
    </style>
    """, unsafe_allow_html=True)

# Nama file CSV Raw Data
FILE_RAW = "Copy of Beneficiaries Monitoring Sheet - AIM ASEAN Dashboard - Raw Data.csv"

# --- 3. FUNGSI LOAD DATA (DENGAN PEMBERSIHAN BARIS KOSONG) ---
@st.cache_data(ttl=10)
def load_data():
    if os.path.exists(FILE_RAW):
        try:
            # header=1 karena baris pertama di filemu itu 'Notes'
            df = pd.read_csv(FILE_RAW, header=1)
            
            # Membersihkan spasi pada nama kolom
            df.columns = df.columns.astype(str).str.strip()
            
            # MENGHAPUS GHOST ROWS (BARIS HANTU)
            # 1. Hapus baris yang seluruhnya kosong (NaN)
            df = df.dropna(how='all')
             
            # 2. Hapus baris jika kolom kunci ('Nama Lengkap') kosong
            if 'Nama Lengkap' in df.columns:
                df = df.dropna(subset=['Nama Lengkap'])
                
            return df
        except Exception as e:
            st.error(f"Gagal baca file: {e}")
            return pd.DataFrame()
    return pd.DataFrame()

df = load_data()

# --- 4. HEADER ---
st.title("🛡️ AIM ASEAN CERTIFIED BENEFICIARIES DASHBOARD")
st.markdown("---")


if not df.empty:
    # --- 5. INTERACTIVE SLICER ---
    st.subheader("🔍 Filter Data")
    sf1, sf2, sf3, sf4, sf5, sf6 = st.columns(6)
    
    def get_opsi(kolom):
        if kolom in df.columns:
            return ["Semua"] + sorted([str(x) for x in df[kolom].dropna().unique()])
        return ["Semua"]

    with sf1: filter_prov = st.selectbox("Provinsi", get_opsi('Provinsi'))
    with sf2: filter_usia = st.selectbox("Rentang Usia", get_opsi('Rentang Usia'))
    with sf3: filter_sektor = st.selectbox("Sektor UMKM", get_opsi('Sektor UMKM'))
    with sf4: filter_gender = st.selectbox("Jenis Kelamin", get_opsi('Jenis Kelamin'))
    with sf5: filter_kat = st.selectbox("Kategori UMKM", get_opsi('Kategori UMKM'))
    with sf6: filter_peny = st.selectbox("Penyelenggara", get_opsi('Penyelenggara'))

    # Logika Filter
    dff = df.copy()
    if filter_prov != "Semua": dff = dff[dff['Provinsi'] == filter_prov]
    if filter_usia != "Semua": dff = dff[dff['Rentang Usia'] == filter_usia]
    if filter_sektor != "Semua": dff = dff[dff['Sektor UMKM'] == filter_sektor]
    if filter_gender != "Semua": dff = dff[dff['Jenis Kelamin'] == filter_gender]
    if filter_kat != "Semua": dff = dff[dff['Kategori UMKM'] == filter_kat]
    if filter_peny != "Semua": dff = dff[dff['Penyelenggara'] == filter_peny]

    st.markdown("###")

    # --- 6. METRIC CARDS ---
    total_peserta = len(dff)
    proyeksi = int(total_peserta * 1.15) # Proyeksi Target +15%
    
    m1, m2, m3, m4 = st.columns(4)
    with m1: st.metric("Total Peserta", f"{total_peserta} Orang")
    with m2: st.metric("Target Proyeksi (+15%)", f"{proyeksi} Orang")
    with m3:
        p_count = len(dff[dff['Jenis Kelamin'] == 'Perempuan']) if 'Jenis Kelamin' in dff.columns else 0
        st.metric("Peserta Perempuan", f"{p_count} Orang")
    with m4:
        st.metric("Peserta Laki-laki", f"{total_peserta - p_count} Orang")

    st.markdown("###")

    # --- 7. VISUALISASI (GRID 3 - 2) ---
    def buat_donut(kolom, judul):
        if kolom in dff.columns and not dff[kolom].empty:
            counts = dff[kolom].value_counts().reset_index()
            counts.columns = [kolom, 'Jumlah']
            
            if counts.empty: return None

            fig = px.pie(counts, names=kolom, values='Jumlah', hole=0.55,
                         color_discrete_sequence=px.colors.qualitative.Pastel)
            
            # Setting agar teks persenan rapi dan di dalam donut
            fig.update_traces(
                textposition='inside', 
                textinfo='percent',    
                hovertemplate="<b>%{label}</b><br>Jumlah: %{value} Orang<br>Persentase: %{percent}"
            )

            # Setting layout: Judul, Legend, dan BACKGROUND TRANSPARAN
            fig.update_layout(
                title=dict(text=f"<b>{judul}</b>", x=0.5, xanchor='center'),
                margin=dict(t=50, b=20, l=10, r=10),
                height=380, 
                showlegend=True,
                legend=dict(orientation="h", yanchor="top", y=-0.1, xanchor="center", x=0.5),
                uniformtext_minsize=11, 
                uniformtext_mode='hide',       # Sembunyikan persenan jika potongan terlalu kecil
                paper_bgcolor='rgba(0,0,0,0)', # Background luar transparan
                plot_bgcolor='rgba(0,0,0,0)'   # Background dalam transparan
            )
            return fig
        return None

    # BARIS 1: 3 Chart
    r1_c1, r1_c2, r1_c3 = st.columns(3)
    with r1_c1:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        fig1 = buat_donut('Sektor UMKM', "Sektor UMKM")
        if fig1: st.plotly_chart(fig1, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with r1_c2:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        fig2 = buat_donut('Rentang Usia', "Rentang Usia")
        if fig2: st.plotly_chart(fig2, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with r1_c3:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        fig3 = buat_donut('Kategori UMKM', "Skala Bisnis")
        if fig3: st.plotly_chart(fig3, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # BARIS 2: 2 Chart
    r2_c1, r2_c2 = st.columns(2)
    with r2_c1:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        fig4 = buat_donut('Penyelenggara', "Penyelenggara Program")
        if fig4: st.plotly_chart(fig4, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with r2_c2:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        fig5 = buat_donut('Provinsi', "Sebaran Wilayah")
        if fig5: st.plotly_chart(fig5, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

else:
    st.warning("⚠️ File tidak ditemukan atau data kosong. Pastikan CSV sudah di-feeding manual di folder yang sama.")

# --- 8. REFRESH BUTTON (Sidebar) ---
if st.sidebar.button("🔄 Refresh Data Terkini"):
    st.cache_data.clear()
    st.rerun()