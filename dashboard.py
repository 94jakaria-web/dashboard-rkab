import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
from datetime import datetime
from PIL import Image

st.set_page_config(
    page_title="Biaya Supporting HO ALL Dept",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.block-container{
    padding-top: 1rem !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>

.main{
    background:#f5f7fa;
}

.kpi-card{
    background:white;
    border-radius:10px;
    padding:8px 6px;
    box-shadow:0px 2px 6px rgba(0,0,0,.12);
    text-align:center;
    min-height:90px;
}

.kpi-title{
    font-size:12px;
    font-weight:bold;
    color:#666;
}

.kpi-value{
    font-size:20px;
    font-weight:bold;
    color:#003366;
    margin-top:4px;
}

</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    df = pd.read_excel(
        "MON BIAYA HO FORM DASHBOARD.xlsx",
        sheet_name="U DASHBOARD"
    )
    df.columns = df.columns.str.strip()
    return df

df = load_data()

df["BUDGET"] = pd.to_numeric(df["BUDGET"], errors="coerce")
df["RKAB"] = pd.to_numeric(df["RKAB"], errors="coerce")
df["AKTUAL"] = pd.to_numeric(df["AKTUAL"], errors="coerce")

for col in df.columns:
    print(col, df[col].dtype)

kolom_numeric = [
    "RKAB",
    "BUDGET",
    "AKTUAL"
]

for col in ["RKAB","BUDGET","AKTUAL"]:
    df[col] = (
        pd.to_numeric(df[col], errors="coerce")
        .fillna(0)
    )
    
df = df.dropna(subset=["RKAB", "BUDGET", "AKTUAL"])

logo_gab = Image.open("logo_gab.png")

st.image(
    logo_gab,
    width=450
)

judul1, judul2 = st.columns([8,2])

with judul1:
    st.markdown("""
    <h2 style='margin-bottom:0px'>
    📊 SERAPAN ANGGARAN HO TAHUN 2026 
    </h2>
    """, unsafe_allow_html=True)
    
with judul2:
    sekarang = datetime.now()
    st.markdown(f"""
    <div style="text-align:right">
        <b>{sekarang.strftime("%d %B %Y")}</b><br>
        {sekarang.strftime("%H:%M:%S")}
    </div>
    """, unsafe_allow_html=True)

st.sidebar.header("🔎 Filter Dashboard")

# PT
pt = st.sidebar.selectbox(
    "Pilih PT",
    ["Semua"] + sorted(df["PT"].dropna().unique())
)

if pt != "Semua":
    df = df[df["PT"] == pt]

# Departemen
dept = st.sidebar.selectbox(
    "Pilih Departemen",
    ["Semua"] + sorted(df["DEPT"].dropna().unique())
)

if dept != "Semua":
    df = df[df["DEPT"] == dept]

# Bulan
bulan = st.sidebar.selectbox(
    "Pilih Bulan",
    ["Semua"] + sorted(df["BULAN"].dropna().unique())
)

if bulan != "Semua":
    df = df[df["BULAN"] == bulan]


rkab = df["RKAB"].sum()

budget = df["BUDGET"].sum()

aktual = df["AKTUAL"].sum()

variance_budget = budget - aktual

variance_rkab = rkab - aktual

persen_budget = (
    aktual / budget * 100
    if budget > 0 else 0
)

persen_rkab = (
    aktual / rkab * 100
    if rkab > 0 else 0
)

variance_rkab = rkab - aktual

def rupiah(x):

    if abs(x) >= 1_000_000_000:
        return f"Rp {x/1_000_000_000:,.2f} M"

    elif abs(x) >= 1_000_000:
        return f"Rp {x/1_000_000:,.2f} Jt"

    elif abs(x) >= 1_000:
        return f"Rp {x/1_000:,.2f} Rb"

    else:
        return f"Rp {x:,.0f}"

st.markdown("")

c1,c2,c3,c4,c5,c6,c7 = st.columns(7)

def card(col, judul, nilai):

    with col:
        st.markdown(f"""
        <div class="kpi-card">

        <div class="kpi-title">
        {judul}
        </div>

        <div class="kpi-value">
        {nilai}
        </div>

        </div>
        """, unsafe_allow_html=True)

card(c1,"💵 Budget", rupiah(budget))
card(c2,"💰 RKAB", rupiah(rkab))
card(c3,"📊 Aktual", rupiah(aktual))
card(c4,"📉 Var Budget", rupiah(variance_budget))
card(c5,"📈 Var RKAB", rupiah(variance_rkab))
card(c6,"🎯 % Budget", f"{persen_budget:.2f}%")
card(c7,"🎯 % RKAB", f"{persen_rkab:.2f}%")

status_budget = "🟢 Aman"
warna_budget = "normal"

if persen_budget >= 80:
    status_budget = "🟡 Waspada"

if persen_budget > 100:
    status_budget = "🔴 Over Budget"
    warna_budget = "inverse"

# Status RKAB
status_rkab = "🟢 Aman"
warna_rkab = "normal"

if persen_rkab >= 80:
    status_rkab = "🟡 Waspada"

if persen_rkab > 100:
    status_rkab = "🔴 Melebihi RKAB"
    warna_rkab = "inverse"


col_status1, col_status2 = st.columns(2)

with col_status1:
    st.info(f"Status Budget : **{status_budget}**")

with col_status2:
    st.info(f"Status RKAB : **{status_rkab}**")
    
st.markdown("""
<div style='margin-top:0px'>
<h3 style="margin-bottom:6px;">
🎬 Capaian Per Departement
</h3>

""", unsafe_allow_html=True)

dept_summary = (
    df.groupby("DEPT", as_index=False)
      .agg({
          "RKAB": "sum",
          "BUDGET": "sum",
          "AKTUAL": "sum"
      })
)

dept_summary["SERAPAN_BUDGET"] = (
    dept_summary["AKTUAL"] /
    dept_summary["BUDGET"] * 100
)

dept_summary["SERAPAN_RKAB"] = (
    dept_summary["AKTUAL"] /
    dept_summary["RKAB"] * 100
)

st_autorefresh(
    interval=5000,
    key="dept_refresh"
)


if "dept_index" not in st.session_state:
    st.session_state.dept_index = 0

if dept_summary.empty:
    st.warning("Tidak ada data sesuai filter.")
    st.stop()
    
jumlah = len(dept_summary)

idx = st.session_state.dept_index % jumlah

dept_now = dept_summary.iloc[idx]

st.markdown(
    "<div style='margin-top:-15px'></div>",
    unsafe_allow_html=True
)
st.markdown(f"""
<div style="
background:#003366;
color:white;
padding:8px;
margin-top:-70px;
margin-bottom:-10px;
border-radius:px;
text-align:center;
font-size:15px;
font-weight:bold;
">
🎯 DEPARTEMEN : {dept_now['DEPT']}
</div>
""", unsafe_allow_html=True)

st.session_state.dept_index += 1

kiri, kanan = st.columns([1, 2])

with kiri:
    fig_budget = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=dept_now["SERAPAN_BUDGET"],
            number={"suffix":"%"},
            gauge={
                "axis":{"range":[0,120]},
                "bar":{"color":"royalblue"},
                "steps":[
                    {"range":[0,80],"color":"lightgreen"},
                    {"range":[80,100],"color":"gold"},
                    {"range":[100,120],"color":"tomato"}
                ]
            }
        )
    )

    fig_budget.update_layout(
        height=120,
        margin=dict(l=0,r=0,t=5,b=0)
    )

    st.plotly_chart(
        fig_budget,
        use_container_width=True,
        config={"displayModeBar":False}
    )

    st.markdown(
        "<div style='text-align:center;font-weight:bold'>📊 Aktual vs Budget</div>",
        unsafe_allow_html=True
    )
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    fig_rkab = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=dept_now["SERAPAN_RKAB"],
            number={"suffix":"%"},
            gauge={
                "axis":{"range":[0,120]},
                "bar":{"color":"darkgreen"},
                "steps":[
                    {"range":[0,80],"color":"lightgreen"},
                    {"range":[80,100],"color":"gold"},
                    {"range":[100,120],"color":"tomato"}
                ]
            }
        )
    )

    fig_rkab.update_layout(
        height=120,
        margin=dict(l=0,r=0,t=5,b=0)
    )

    st.plotly_chart(
        fig_rkab,
        use_container_width=True,
        config={"displayModeBar":False}
    )

    st.markdown(
        "<div style='text-align:center;font-weight:bold'>📈 Aktual vs RKAB</div>",
        unsafe_allow_html=True
    )

with kanan:
    chart = (
        df[df["DEPT"] == dept_now["DEPT"]]
        .groupby("BULAN", as_index=False)
        .agg({
            "RKAB":"sum",
            "BUDGET":"sum",
            "AKTUAL":"sum"
        })
    )

    bulan_map = {
        1:"Jan",2:"Feb",3:"Mar",4:"Apr",
        5:"Mei",6:"Jun",7:"Jul",8:"Agu",
        9:"Sep",10:"Okt",11:"Nov",12:"Des"
    }

    chart = chart.sort_values("BULAN")
    chart["Nama Bulan"] = chart["BULAN"].map(bulan_map)

    fig = go.Figure()

    fig.add_bar(
        name="RKAB",
        x=chart["Nama Bulan"],
        y=chart["RKAB"]/1_000_000_000
    )

    fig.add_bar(
        name="Budget",
        x=chart["Nama Bulan"],
        y=chart["BUDGET"]/1_000_000_000
    )

    fig.add_trace(
        go.Scatter(
            name="Aktual",
            x=chart["Nama Bulan"],
            y=chart["AKTUAL"]/1_000_000_000,
            mode="lines+markers",
            line=dict(width=4)
        )
    )

    fig.update_layout(
        height=350,
        barmode="group",
        title=f"Aktual vs Budget vs RKAB perbulan",
        yaxis_title="Miliar Rupiah"
    )

    fig.update_layout(
        template="plotly_white",
        barmode="group",
        height=350,
        legend_title="Keterangan",
        xaxis_title="Bulan",
        yaxis_title="Miliar Rupiah"
    )

    st.markdown(
        "<div style='margin-top:-40px'></div>",
        unsafe_allow_html=True
    )
    st.plotly_chart(fig, use_container_width=True)    

st.markdown(
"""
<div style='margin-top:-10px'>
<h4>📋 Ringkasan Departemen</h4>
</div>
""",
unsafe_allow_html=True
)

d1,d2,d3,d4,d5,d6,d7 = st.columns(7)

card(
    d1,
    "💰 RKAB",
    rupiah(dept_now["RKAB"])
)

card(
    d2,
    "💵 Budget",
    rupiah(dept_now["BUDGET"])
)

card(
    d3,
    "📊 Aktual",
    rupiah(dept_now["AKTUAL"])
)

card(
    d4,
    "📉 Variance",
    rupiah(
        dept_now["BUDGET"] -
        dept_now["AKTUAL"]
    )
)

card(
    d5,
    "📉 Variance",
    rupiah(
        dept_now["RKAB"] -
        dept_now["AKTUAL"]
    )
)

card(
    d6,
    "🎯 % Budget",
    f"{dept_now['SERAPAN_BUDGET']:.2f}%"
)

card(
    d7,
    "🎯 % RKAB",
    f"{dept_now['SERAPAN_RKAB']:.2f}%"
)

d1,d2,d3,d4,d5,d6,d7 = st.columns(7)
