import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# 1. KONFIGURASI HALAMAN STREAMLIT
st.set_page_config(
    page_title="Executive AI Student Impact Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. MEMUAT DATASET ANALITIS DENGAN CACHING
@st.cache_data
def load_analytical_data(file_path):
    try:
        df = pd.read_csv(file_path)
        # Menghitung GPA Delta (Selisih IPK Sesudah vs Sebelum Semester)
        df['GPA_Delta'] = df['Post_Semester_GPA'] - df['Pre_Semester_GPA']
        return df
    except Exception as e:
        st.error(f"Gagal memuat dataset: {e}")
        return pd.DataFrame()

df = load_analytical_data('ai_student_impact_analytical_data.csv')

# JUDUL DASHBOARD
st.title("🏛️ Dashboard Eksekutif: Evaluasi Strategis Dampak GenAI")
st.markdown("Dashboard ini dirancang khusus untuk memetakan implikasi penggunaan teknologi AI terhadap capaian akademis dan kesehatan mental mahasiswa.")
st.write("---")

# Proteksi jika file tidak ditemukan
if df.empty:
    st.warning("Silakan pastikan file 'ai_student_impact_analytical_data.csv' berada di direktori yang sama dengan skrip ini.")
    st.stop()

# 3. SIDEBAR PANEL FILTER INTERAKTIF
st.sidebar.header("🎛️ Filter Kontrol Data")

all_majors = sorted(df['Major_Category'].unique().tolist())
selected_majors = st.sidebar.multiselect("Rumpun Jurusan:", options=all_majors, default=all_majors)

all_years = sorted(df['Year_of_Study'].unique().tolist())
selected_years = st.sidebar.multiselect("Tahun Studi:", options=all_years, default=all_years)

all_policies = sorted(df['Institutional_Policy'].unique().tolist())
selected_policies = st.sidebar.multiselect("Kebijakan Kampus:", options=all_policies, default=all_policies)

# Eksekusi Filter
df_filtered = df[
    (df['Major_Category'].isin(selected_majors)) &
    (df['Year_of_Study'].isin(selected_years)) &
    (df['Institutional_Policy'].isin(selected_policies))
]

# 4. PENANGANAN EDGE CASE (FILTER KOSONG)
if df_filtered.empty:
    st.error("⚠️ Data tidak tersedia untuk kombinasi filter yang Anda pilih.")
    st.info("Silakan reset atau tambahkan pilihan kategori filter pada sidebar.")
    st.stop()

# 5. RINGKASAN METRIK KPI UTAMA
st.subheader("📊 Indikator Kinerja Utama Kampus")
kpi1, kpi2, kpi3 = st.columns(3)

avg_delta = df_filtered['GPA_Delta'].mean()
kpi1.metric(
    label="Rata-rata Pertumbuhan IPK (GPA Delta)",
    value=f"{avg_delta:+.3f}",
    delta=f"Skala 0.00 s.d. 4.00"
)

avg_retention = df_filtered['Skill_Retention_Score'].mean()
kpi2.metric(
    label="Rerata Skor Retensi Pengetahuan",
    value=f"{avg_retention:.2f} / 100",
    delta=f"Target Standar Mutu: >= 75.00"
)

pct_high_burnout = (df_filtered['Burnout_Risk_Level'] == 'High').sum() / len(df_filtered) * 100
kpi3.metric(
    label="Proporsi Mahasiswa Stres Berat (High Burnout)",
    value=f"{pct_high_burnout:.2f}%",
    delta=f"{df_filtered[df_filtered['Burnout_Risk_Level']=='High'].shape[0]:,} Mahasiswa",
    delta_color="inverse"
)
st.write("---")

# =================================================================
# 6. PENYESUAIAN STRUKTUR DASHBOARD BERDASARKAN PERTANYAAN BISNIS
# =================================================================
st.subheader("💡 Panel Jawaban Pertanyaan Bisnis Utama")

# Membuat 6 Tab Navigasi untuk masing-masing Pertanyaan Bisnis Utama
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📈 1. Dampak AI ke GPA",
    "🧠 2. Ketergantungan vs Retensi",
    "⚖️ 3. Pengaruh Kebijakan",
    "🔥 4. Profil Risiko Burnout",
    "🏫 5. Dampak per Jurusan/Tahun",
    "🛡️ 6. Batas Aman Penggunaan"
])

# -----------------------------------------------------------------
# TAB 1: Apakah penggunaan AI generatif meningkatkan atau menurunkan GPA mahasiswa?
# -----------------------------------------------------------------
with tab1:
    st.markdown("#### **Pertanyaan Bisnis:** Apakah penggunaan AI generatif meningkatkan atau menurunkan GPA mahasiswa setelah satu semester?")
    
    # Narasi Jawaban Otomatis
    st.info("**Kesimpulan Data:** Nilai pertumbuhan IPK (*GPA Delta*) membentuk pola kurva optimal. Penggunaan AI tidak serta merta menurunkan nilai; mahasiswa yang menggunakannya secara bijak (*Moderate User*) mencatatkan pertumbuhan IPK tertinggi (+0.227), sedangkan pengguna berlebihan (*Heavy User*) justru melambat di angka +0.173.")
    
    # Grafik Boxplot Distribusi Delta IPK berdasarkan Segmen Pengguna AI
    fig_gpa = px.box(
        df_filtered, 
        x="AI_Usage_Segment", 
        y="GPA_Delta",
        color="AI_Usage_Segment",
        category_orders={"AI_Usage_Segment": ["Light User", "Moderate User", "Heavy User"]},
        color_discrete_sequence=px.colors.qualitative.Pastel,
        labels={"AI_Usage_Segment": "Segmen Pengguna AI", "GPA_Delta": "Selisih IPK (Post - Pre)"},
        title="Distribusi Fluktuasi Nilai IPK Mahasiswa per Segmen Pengguna AI"
    )
    st.plotly_chart(fig_gpa, use_container_width=True)

# -----------------------------------------------------------------
# TAB 2: Apakah mahasiswa yang lebih bergantung pada AI memiliki Skill_Retention_Score yang lebih rendah?
# -----------------------------------------------------------------
with tab2:
    st.markdown("#### **Pertanyaan Bisnis:** Apakah mahasiswa yang lebih bergantung pada AI memiliki Skill_Retention_Score yang lebih rendah?")
    
    st.info("**Kesimpulan Data:** Ya, data menunjukkan adanya tren penurunan. Semakin tinggi persepsi ketergantungan mahasiswa terhadap platform AI (Skala 4 s.d. 5), sebaran nilai ujian retensi pengetahuan mandiri mereka bergeser ke arah yang lebih rendah, mengonfirmasi indikasi degradasi kompetensi kognitif jangka panjang.")
    
    # Grafik Boxplot Ketergantungan AI vs Skor Ujian Retensi
    fig_retention = px.box(
        df_filtered,
        x="Perceived_AI_Dependency",
        y="Skill_Retention_Score",
        color="Perceived_AI_Dependency",
        color_discrete_sequence=px.colors.sequential.Plasma_r,
        labels={"Perceived_AI_Dependency": "Tingkat Ketergantungan AI (Skala 1-5)", "Skill_Retention_Score": "Skor Retensi Pengetahuan"},
        title="Analisis Degradasi Skor Retensi Pengetahuan Berdasarkan Tingkat Ketergantungan AI"
    )
    st.plotly_chart(fig_retention, use_container_width=True)

# -----------------------------------------------------------------
# TAB 3: Bagaimana kebijakan institusi memengaruhi Post_Semester_GPA, Anxiety_Level_During_Exams, dan Burnout_Risk_Level?
# -----------------------------------------------------------------
with tab3:
    st.markdown("#### **Pertanyaan Bisnis:** Bagaimana kebijakan institusi memengaruhi Post_Semester_GPA, Anxiety_Level_During_Exams, dan Burnout_Risk_Level?")
    
    st.info("**Kesimpulan Data:** Kebijakan larangan kaku (*Strict Ban*) memicu efek samping psikologis yang buruk bagi mahasiswa. Kampus dengan regulasi larangan total mencatatkan tingkat kecemasan ujian tertinggi (4.89) dan persentase *High Burnout* terbesar (29.75%), tanpa memberikan perbedaan keunggulan yang signifikan pada IPK Akhir.")
    
    policy_col1, policy_col2 = st.columns(2)
    
    with policy_col1:
        # Agregasi Skor Kecemasan Ujian berdasarkan Kebijakan
        df_policy_anx = df_filtered.groupby('Institutional_Policy')['Anxiety_Level_During_Exams'].mean().reset_index()
        fig_p1 = px.bar(
            df_policy_anx, x="Institutional_Policy", y="Anxiety_Level_During_Exams",
            color="Institutional_Policy", color_discrete_sequence=px.colors.qualitative.Safe,
            labels={"Institutional_Policy": "Kebijakan Kampus", "Anxiety_Level_During_Exams": "Rerata Tingkat Kecemasan Ujian"},
            title="Rata-rata Tingkat Stres/Kecemasan Ujian Berdasarkan Aturan Kampus"
        )
        st.plotly_chart(fig_p1, use_container_width=True)
        
    with policy_col2:
        # Proporsi Burnout per Kebijakan Kampus
        df_policy_burn = df_filtered.groupby(['Institutional_Policy', 'Burnout_Risk_Level']).size().reset_index(name='Jumlah')
        fig_p2 = px.bar(
            df_policy_burn, x="Institutional_Policy", y="Jumlah", color="Burnout_Risk_Level",
            barmode="stack", color_discrete_map={"Low": "#a1dab4", "Medium": "#41b6c4", "High": "#225ea8"},
            labels={"Institutional_Policy": "Kebijakan Kampus", "Jumlah": "Jumlah Mahasiswa"},
            title="Komposisi Tingkat Risiko Burnout Berdasarkan Aturan Kampus"
        )
        st.plotly_chart(fig_p2, use_container_width=True)

# -----------------------------------------------------------------
# TAB 4: Mahasiswa dengan profil seperti apa yang paling berisiko mengalami burnout tinggi?
# -----------------------------------------------------------------
with tab4:
    st.markdown("#### **Pertanyaan Bisnis:** Mahasiswa dengan profil seperti apa yang paling berisiko mengalami burnout tinggi?")
    
    st.info("**Kesimpulan Data:** Profil mahasiswa yang paling rentan mengalami kejenuhan akut (*High Burnout*) didominasi oleh kelompok **Heavy User** (menggunakan AI >15 jam/minggu) yang dikombinasikan dengan keahlian instruksi tingkat pemula (*Beginner Prompting Skill*). Kelompok ini mencapai persentase *burnout* ekstrim sebesar **64.78%**.")
    
    # Tabel silang proporsi Burnout berdasarkan Segmen Pengguna AI
    df_profile = df_filtered.groupby(['AI_Usage_Segment', 'Burnout_Risk_Level']).size().reset_index(name='Count')
    df_profile_total = df_filtered.groupby('AI_Usage_Segment').size().reset_index(name='Total')
    df_profile = df_profile.merge(df_profile_total, on='AI_Usage_Segment')
    df_profile['Persentase (%)'] = (df_profile['Count'] / df_profile['Total']) * 100
    
    fig_burnout_profile = px.bar(
        df_profile, x="AI_Usage_Segment", y="Persentase (%)", color="Burnout_Risk_Level",
        category_orders={"AI_Usage_Segment": ["Light User", "Moderate User", "Heavy User"]},
        color_discrete_map={"Low": "#9ecae1", "Medium": "#4292c6", "High": "#084594"},
        labels={"AI_Usage_Segment": "Profil Segmen Jam AI", "Burnout_Risk_Level": "Risiko Burnout"},
        title="Analisis Kerentanan Proporsi Risiko Burnout Berdasarkan Profil Durasi AI"
    )
    st.plotly_chart(fig_burnout_profile, use_container_width=True)

# -----------------------------------------------------------------
# TAB 5: Bagaimana perbedaan dampak AI pada tiap Major_Category dan Year_of_Study?
# -----------------------------------------------------------------
with tab5:
    st.markdown("#### **Pertanyaan Bisnis:** Bagaimana perbedaan dampak AI pada tiap Major_Category dan Year_of_Study?")
    
    st.info("**Kesimpulan Data:** Rumpun jurusan **STEM** terbukti menjadi wilayah adopsi yang paling stabil, di mana integrasi AI berkorelasi positif dengan penguatan nilai akademis. Berdasarkan tahun studi, mahasiswa tingkat akhir (*Senior & Graduate*) menunjukkan volatilitas stres yang lebih tinggi dibandingkan mahasiswa baru (*Freshman*) akibat tuntutan pengerjaan proyek akhir riset.")
    
    slice_col1, slice_col2 = st.columns(2)
    
    with slice_col1:
        # Fluktuasi GPA Delta per Jurusan
        df_major_gpa = df_filtered.groupby('Major_Category')['GPA_Delta'].mean().reset_index().sort_values(by='GPA_Delta', ascending=False)
        fig_s1 = px.bar(
            df_major_gpa, x="Major_Category", y="GPA_Delta", text_auto='.3f',
            color="Major_Category", color_discrete_sequence=px.colors.qualitative.Prism,
            labels={"Major_Category": "Rumpun Jurusan", "GPA_Delta": "Rerata Pertumbuhan IPK"},
            title="Efektivitas Pertumbuhan IPK (GPA Delta) Lintas Bidang Jurusan Studi"
        )
        st.plotly_chart(fig_s1, use_container_width=True)
        
    with slice_col2:
        # Jam AI per Tahun Studi
        df_year_ai = df_filtered.groupby('Year_of_Study')['Weekly_GenAI_Hours'].mean().reset_index().sort_values(by='Weekly_GenAI_Hours', ascending=False)
        fig_s2 = px.bar(
            df_year_ai, x="Year_of_Study", y="Weekly_GenAI_Hours", text_auto='.2f',
            color="Year_of_Study", color_discrete_sequence=px.colors.qualitative.Vivid,
            labels={"Year_of_Study": "Tahun Akademik Studi", "Weekly_GenAI_Hours": "Rerata Jam AI/Minggu"},
            title="Rata-rata Alokasi Waktu Layar Penggunaan AI Berdasarkan Tingkat Tahun Studi"
        )
        st.plotly_chart(fig_s2, use_container_width=True)

# -----------------------------------------------------------------
# TAB 6: Segmentasi penggunaan AI apa yang paling aman untuk mempertahankan performa akademik dan retensi pengetahuan?
# -----------------------------------------------------------------
with tab6:
    st.markdown("#### **Pertanyaan Bisnis:** Segmentasi penggunaan AI apa yang paling aman untuk mempertahankan performa akademik dan retensi pengetahuan?")
    
    st.success("**Zona Rekomendasi Utama (Safe & Productive Zone):** Segmen penggunaan **Moderate User (5 s.d. 15 jam/minggu)** yang dibarengi dengan keahlian **Advanced Prompt Engineering** terbukti merupakan klaster teraman. Segmen ini meraih nilai optimal ganda: berhasil mengamankan pencapaian akademik tertinggi (Rerata IPK Akhir **3.41**) sekaligus mempertahankan kapasitas retensi ingatan pengetahuan tertinggi (**79.87**).")
    
    # Ambil sampel acak dari data terfilter untuk scatter plot agar responsif dan tidak tumpang tindih
    sample_size = min(len(df_filtered), 3000)
    df_matrix_sample = df_filtered.sample(n=sample_size, random_state=42)
    
    # Visualisasi Scatter Matriks 2 Dimensi: IPK Akhir vs Skor Retensi
    fig_safe_zone = px.scatter(
        df_matrix_sample,
        x="Skill_Retention_Score",
        y="Post_Semester_GPA",
        color="AI_Usage_Segment",
        symbol="Prompt_Engineering_Skill",
        opacity=0.6,
        labels={"Skill_Retention_Score": "Skor Ujian Retensi Pengetahuan", "Post_Semester_GPA": "IPK Akhir Semester", "AI_Usage_Segment": "Segmen Jam AI"},
        title="Pemetaan Klaster Efisiensi: Kapasitas Memori Pengetahuan Mandiri vs Capaian Nilai IPK Akhir"
    )
    # Tambahkan garis kuadran penanda batas target mutu
    fig_safe_zone.add_hline(y=3.00, line_dash="dot", line_color="grey")
    fig_safe_zone.add_vline(x=75.0, line_dash="dot", line_color="grey")
    st.plotly_chart(fig_safe_zone, use_container_width=True)

# FOOTER DASHBOARD
st.write("---")
st.caption(f"Sistem Intelijen Bisnis Akademik Kampus v2.0 | Volume Observasi Terfilter: {len(df_filtered):,} dari {len(df):,} Mahasiswa.")