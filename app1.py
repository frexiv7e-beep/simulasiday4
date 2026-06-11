import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# 1. KONFIGURASI HALAMAN STREAMLIT
st.set_page_config(
    page_title="AI Student Impact Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. FUNGSI CACHING UNTUK MEMUAT DATA (Optimasi Performa)
@st.cache_data
def load_analytical_data(file_path):
    try:
        df = pd.read_csv(file_path)
        # Hitung GPA Delta sebagai kolom kalkulasi baru untuk visualisasi/KPI
        df['GPA_Delta'] = df['Post_Semester_GPA'] - df['Pre_Semester_GPA']
        return df
    except Exception as e:
        st.error(f"Gagal memuat dataset analitis: {e}")
        return pd.DataFrame()

# Memuat data (Pastikan file berada di direktori yang sama)
df = load_analytical_data('ai_student_impact_analytical_data.csv')

# JUDUL UTAMA DASHBOARD
st.title("🎓 Dampak Adopsi GenAI Terhadap Mahasiswa")
st.markdown("Analisis komprehensif mengenai implikasi jam penggunaan GenAI terhadap Performa Akademik (GPA), Retensi Keahlian, dan Risiko *Burnout*.")
st.write("---")

# Jika data kosong (gagal dimuat), hentikan eksekusi dashboard
if df.empty:
    st.warning("Silakan periksa apakah file 'ai_student_impact_analytical_data.csv' sudah ada di direktori aplikasi Anda.")
    st.stop()

# 3. SIDEBAR FILTER INTERAKTIF
st.sidebar.header("🎛️ Panel Filter Analisis")

# Filter 1: Major Category
all_majors = sorted(df['Major_Category'].unique().tolist())
selected_majors = st.sidebar.multiselect(
    "Rumpun Jurusan (Major Category):",
    options=all_majors,
    default=all_majors
)

# Filter 2: Year of Study
all_years = sorted(df['Year_of_Study'].unique().tolist())
selected_years = st.sidebar.multiselect(
    "Tahun Studi (Year of Study):",
    options=all_years,
    default=all_years
)

# Filter 3: Institutional Policy
all_policies = sorted(df['Institutional_Policy'].unique().tolist())
selected_policies = st.sidebar.multiselect(
    "Kebijakan Institusi (Institutional Policy):",
    options=all_policies,
    default=all_policies
)

# PROSES FILTERING DATA
df_filtered = df[
    (df['Major_Category'].isin(selected_majors)) &
    (df['Year_of_Study'].isin(selected_years)) &
    (df['Institutional_Policy'].isin(selected_policies))
]

# 5. PENANGANAN EDGE CASE: DATA KOSONG AKIBAT FILTER
if df_filtered.empty:
    st.error("⚠️ Data tidak tersedia untuk kombinasi filter ini.")
    st.info("Silakan ubah atau tambah pilihan filter Anda pada panel sebelah kiri (Sidebar).")
    st.stop()

# 4. BAGIAN KPI UTAMA (METRICS BOARD)
st.subheader("📊 Indikator Kinerja Utama (KPI)")
col1, col2, col3 = st.columns(3)

# KPI 1: Rata-rata GPA Delta
avg_gpa_delta = df_filtered['GPA_Delta'].mean()
col1.metric(
    label="Rata-rata Delta IPK (Post - Pre)",
    value=f"{avg_gpa_delta:+.3f}",
    delta=f"{avg_gpa_delta:.3f} poin",
    delta_color="normal" if avg_gpa_delta >= 0 else "inverse"
)

# KPI 2: Rata-rata Skill Retention Score
avg_retention = df_filtered['Skill_Retention_Score'].mean()
col2.metric(
    label="Rata-rata Skor Retensi Keahlian",
    value=f"{avg_retention:.2f} / 100",
    delta=f"Target: >75.00"
)

# KPI 3: Persentase Mahasiswa Berisiko High Burnout
high_burnout_count = (df_filtered['Burnout_Risk_Level'] == 'High').sum()
pct_high_burnout = (high_burnout_count / len(df_filtered)) * 100
col3.metric(
    label="Proporsi Mahasiswa 'High Burnout'",
    value=f"{pct_high_burnout:.2f}%",
    delta=f"{high_burnout_count:,} Mahasiswa",
    delta_color="inverse"
)

st.write("---")

# 5. IMPLEMENTASI VISUALISASI INTERAKTIF (PLOTLY)
st.subheader("🔍 Eksplorasi Visual Mendalam")

# Baris 1 Visualisasi (2 Kolom)
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.markdown("### 1. Perbandingan IPK Sebelum vs Sesudah Per Jurusan")
    # Restrukturisasi data wide ke long untuk Plotly Express Boxplot
    df_melted_gpa = pd.melt(
        df_filtered,
        id_vars=['Major_Category'],
        value_vars=['Pre_Semester_GPA', 'Post_Semester_GPA'],
        var_name='Periode_GPA',
        value_name='Skor_GPA'
    )
    df_melted_gpa['Periode_GPA'] = df_melted_gpa['Periode_GPA'].map({
        'Pre_Semester_GPA': 'Sebelum Semester', 'Post_Semester_GPA': 'Sesudah Semester'
    })
    
    fig1 = px.box(
        df_melted_gpa, 
        x="Major_Category", 
        y="Skor_GPA", 
        color="Periode_GPA",
        color_discrete_sequence=px.colors.qualitative.Set2,
        labels={"Major_Category": "Jurusan", "Skor_GPA": "Nilai IPK", "Periode_GPA": "Periode"}
    )
    fig1.update_layout(margin=dict(l=20, r=20, t=10, b=20), legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    st.plotly_chart(fig1, use_container_width=True)

with row1_col2:
    st.markdown("### 2. Pengaruh Durasi AI Mingguan Terhadap IPK Akhir")
    # Menggunakan sampel data jika baris terlalu besar (>10k) agar Plotly tetap responsif render-nya
    sample_size = min(len(df_filtered), 5000)
    df_sample = df_filtered.sample(n=sample_size, random_state=42)
    
    fig2 = px.scatter(
        df_sample, 
        x="Weekly_GenAI_Hours", 
        y="Post_Semester_GPA",
        color="AI_Usage_Segment",
        trendline="ols",  # Menambahkan trendline regresi linear otomatis
        trendline_color_override="red",
        opacity=0.5,
        labels={"Weekly_GenAI_Hours": "Jam AI/Minggu", "Post_Semester_GPA": "IPK Akhir", "AI_Usage_Segment": "Segmen Pengguna"}
    )
    fig2.update_layout(margin=dict(l=20, r=20, t=10, b=20))
    st.plotly_chart(fig2, use_container_width=True)


# Baris 2 Visualisasi (2 Kolom)
row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    st.markdown("### 3. Pengaruh Jam AI Terhadap Retensi Keahlian")
    fig3 = px.scatter(
        df_sample, 
        x="Weekly_GenAI_Hours", 
        y="Skill_Retention_Score",
        color="Prompt_Engineering_Skill",
        color_discrete_sequence=px.colors.qualitative.Safe,
        opacity=0.5,
        labels={"Weekly_GenAI_Hours": "Jam AI/Minggu", "Skill_Retention_Score": "Skor Retensi Keahlian", "Prompt_Engineering_Skill": "Skill Prompt"}
    )
    # Menambahkan garis horizontal penanda target mutu retensi minimum (misal: 75)
    fig3.add_hline(y=75, line_dash="dash", line_color="orange", annotation_text="Batas Target Mutu")
    fig3.update_layout(margin=dict(l=20, r=20, t=10, b=20))
    st.plotly_chart(fig3, use_container_width=True)

with row2_col2:
    st.markdown("### 4. Proporsi Risiko Burnout Berdasarkan Kebijakan Kampus")
    # Menghitung agregasi persentase silang (Crosstab)
    df_pivot = df_filtered.groupby(['Institutional_Policy', 'Burnout_Risk_Level']).size().reset_index(name='Count')
    df_total = df_filtered.groupby(['Institutional_Policy']).size().reset_index(name='Total')
    df_pivot = df_pivot.merge(df_total, on='Institutional_Policy')
    df_pivot['Percentage'] = (df_pivot['Count'] / df_pivot['Total']) * 100

    fig4 = px.bar(
        df_pivot, 
        x="Institutional_Policy", 
        y="Percentage", 
        color="Burnout_Risk_Level",
        category_orders={"Burnout_Risk_Level": ["Low", "Medium", "High"]},
        color_discrete_map={"Low": "#a1dab4", "Medium": "#41b6c4", "High": "#225ea8"},
        labels={"Institutional_Policy": "Kebijakan Kampus", "Percentage": "Proporsi (%)", "Burnout_Risk_Level": "Risiko Burnout"}
    )
    fig4.update_layout(margin=dict(l=20, r=20, t=10, b=20), barmode='stack')
    st.plotly_chart(fig4, use_container_width=True)


# Baris 3 Visualisasi (1 Kolom Penuh untuk Heatmap Korelasi)
st.write("---")
st.markdown("### 5. Heatmap Matriks Korelasi Antar Variabel Numerik")

columns_to_corr = [
    'Pre_Semester_GPA', 'Weekly_GenAI_Hours', 'Tool_Diversity', 
    'Traditional_Study_Hours', 'Perceived_AI_Dependency', 
    'Anxiety_Level_During_Exams', 'Post_Semester_GPA', 'Skill_Retention_Score'
]
corr_matrix = df_filtered[columns_to_corr].corr()

# Membangun heatmap menggunakan objek go.Heatmap agar layout teks annotasi presisi
fig5 = go.Figure(data=go.Heatmap(
    z=corr_matrix.values,
    x=corr_matrix.columns,
    y=corr_matrix.index,
    colorscale='RdBu',
    zmin=-1, zmax=1,
    text=np.round(corr_matrix.values, 2),
    texttemplate="%{text}",
    hoverinfo='z'
))
fig5.update_layout(
    margin=dict(l=20, r=20, t=10, b=20),
    height=500
)
st.plotly_chart(fig5, use_container_width=True)

# 6. BAGIAN DATA SUMMARY FOOTER
st.write("---")
st.caption(f"Dashboard Data Analitis Berjalan | Total Data Terfilter Saat Ini: {len(df_filtered):,} dari {len(df):,} Mahasiswa.")