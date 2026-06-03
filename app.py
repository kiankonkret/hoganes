import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Höganäs Skolmåltidsanalys 2025",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    [data-testid="stSidebar"] { background-color: #0f172a; }
    [data-testid="stSidebar"] * { color: #cbd5e1 !important; }
    [data-testid="stSidebar"] .stRadio label { color: #e2e8f0 !important; }
    .kpi-card { background: white; border-radius: 12px; padding: 20px; border: 1px solid #e2e8f0; box-shadow: 0 1px 3px rgba(0,0,0,0.06); }
    .kpi-value { font-size: 28px; font-weight: 700; color: #0f172a; }
    .kpi-label { font-size: 13px; color: #64748b; margin-bottom: 4px; }
    .kpi-sub { font-size: 12px; color: #94a3b8; margin-top: 4px; }
    .footnote { font-size: 11px; color: #94a3b8; margin-top: 8px; padding: 8px 12px; background: #f8fafc; border-radius: 6px; border-left: 3px solid #e2e8f0; }
    .footnote-verified { border-left-color: #22c55e; }
    .footnote-indicative { border-left-color: #f59e0b; }
    .footnote-scenario { border-left-color: #8b5cf6; }
    .flag-high { background: #fef2f2; border: 1px solid #fecaca; border-radius: 8px; padding: 12px 16px; margin-bottom: 8px; }
    .flag-medium { background: #fffbeb; border: 1px solid #fde68a; border-radius: 8px; padding: 12px 16px; margin-bottom: 8px; }
    .flag-info { background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 8px; padding: 12px 16px; margin-bottom: 8px; }
    h1 { color: #0f172a !important; }
    h2 { color: #1e293b !important; }
    h3 { color: #334155 !important; }
</style>
""", unsafe_allow_html=True)

# ─── Data loading ─────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    base = Path(__file__).parent / "data"
    waste = pd.read_csv(base / "agg_waste_by_unit.csv")
    waste_week = pd.read_csv(base / "agg_waste_by_week.csv")
    contract = pd.read_csv(base / "agg_contract_by_unit.csv")
    purchase_unit = pd.read_csv(base / "agg_purchase_by_unit.csv")
    purchase_vg = pd.read_csv(base / "agg_purchase_by_varugrupp.csv")
    dq = pd.read_csv(base / "data_quality_findings.csv")
    return waste, waste_week, contract, purchase_unit, purchase_vg, dq

waste_df, waste_week_df, contract_df, purchase_unit_df, purchase_vg_df, dq_df = load_data()

# Seed data for ordering precision and plate waste (from verified analysis)
ordering_data = pd.DataFrame([
    {"enhet": "Kullagymnasiet", "verksamhetstyp": "Skola/gymnasium", "viktad_pct": 21.1, "max_vecka_pct": 59.5},
    {"enhet": "Lerbergsskolan",  "verksamhetstyp": "Skola/gymnasium", "viktad_pct": 13.7, "max_vecka_pct": 46.0},
    {"enhet": "Bruksskolan",     "verksamhetstyp": "Skola/gymnasium", "viktad_pct": 11.9, "max_vecka_pct": 77.8},
    {"enhet": "Vikenskolan",     "verksamhetstyp": "Skola/gymnasium", "viktad_pct": 5.3,  "max_vecka_pct": 44.5},
    {"enhet": "Nyhamnsskolan",   "verksamhetstyp": "Skola/gymnasium", "viktad_pct": 5.3,  "max_vecka_pct": 19.1},
    {"enhet": "Vikhaga",         "verksamhetstyp": "Äldreomsorg/övrigt", "viktad_pct": 2.5, "max_vecka_pct": 5.3},
    {"enhet": "Revets förskola", "verksamhetstyp": "Förskola",        "viktad_pct": 1.8,  "max_vecka_pct": 59.4},
    {"enhet": "Svanebäcks förskola", "verksamhetstyp": "Förskola",   "viktad_pct": 0.9,  "max_vecka_pct": 9.3},
])

plate_data = pd.DataFrame([
    {"verksamhetstyp": "Skola/gymnasium",    "tallrikssvinn": 67.7, "ovrigt": 32.3, "obs": 310},
    {"verksamhetstyp": "Äldreomsorg/övrigt", "tallrikssvinn": 38.7, "ovrigt": 61.3, "obs": 104},
    {"verksamhetstyp": "Förskola",           "tallrikssvinn": 34.2, "ovrigt": 65.8, "obs": 506},
])

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🍽️ Höganäs\n**Skolmåltidsanalys 2025**")
    st.markdown("---")
    page = st.radio("Navigera", [
        "📊 Översikt",
        "🗑️ Svinnanalys",
        "🎯 Beställningsprecision",
        "🛒 Inköp & ekonomi",
        "📋 Avtalstrohet",
        "⚠️ Datakvalitet",
    ])
    st.markdown("---")
    st.markdown("**Filter**")
    vt_options = ["Alla", "Förskola", "Skola/gymnasium", "Äldreomsorg/övrigt"]
    selected_vt = st.selectbox("Verksamhetstyp", vt_options)
    all_units = ["Alla"] + sorted(waste_df["enhet_norm"].dropna().unique().tolist()) if "enhet_norm" in waste_df.columns else ["Alla"]
    selected_enhet = st.selectbox("Enhet", all_units)
    st.markdown("---")
    st.caption("Data: Höganäs kommun 2025\nAnalys: Verifierade tabeller D1–D10")

def footnote(text, kind="verified"):
    icons = {"verified": "✅ Verifierat", "indicative": "⚠️ Indikativt", "scenario": "🔬 Scenario"}
    st.markdown(f'<div class="footnote footnote-{kind}"><b>{icons.get(kind,"ℹ️")}</b>: {text}</div>', unsafe_allow_html=True)

def apply_filter(df, vt_col="verksamhetstyp", unit_col="enhet_norm"):
    d = df.copy()
    if selected_vt != "Alla" and vt_col in d.columns:
        d = d[d[vt_col] == selected_vt]
    if selected_enhet != "Alla" and unit_col in d.columns:
        d = d[d[unit_col] == selected_enhet]
    return d

# ─── OVERVIEW ─────────────────────────────────────────────────────────────────
if page == "📊 Översikt":
    st.title("📊 Översikt")
    st.caption("Höganäs skolmåltidsanalys 2025 — helårsdata")

    col1, col2, col3, col4 = st.columns(4)
    total_waste = waste_df["total_svinn_kg"].sum() if "total_svinn_kg" in waste_df.columns else 52172
    total_inkop = purchase_unit_df["total_inköp_kr"].sum() if "total_inköp_kr" in purchase_unit_df.columns else 16912014
    with col1:
        st.metric("🗑️ Totalt matsvinn", f"{total_waste:,.0f} kg".replace(",", " "), help="Alla enheter, helår 2025 (D5)")
    with col2:
        st.metric("🛒 Total inköpskostnad", f"{total_inkop/1_000_000:.1f} Mkr", help="Råvaruinköp, helår 2025 (D2)")
    with col3:
        st.metric("🏢 Antal enheter", "21", help="Skolor, förskolor, äldreomsorg")
    with col4:
        st.metric("⚠️ Kritiska datakvalitetsflaggor", "2", help="Nyhamnsgården och Solgläntans förskola")

    st.markdown("---")
    col_a, col_b = st.columns([3, 2])

    with col_a:
        st.subheader("Svinn per enhet — kg per beställd portion")
        plot_df = waste_df.copy()
        if "enhet_norm" in plot_df.columns and "kg_per_beställd_svinnblad" in plot_df.columns:
            # Exclude data quality anomalies from overview chart
            anomalies = {"nyhamnsgården", "solgläntans förskola"}
            plot_df = plot_df[~plot_df["enhet_norm"].str.lower().isin(anomalies)]
            plot_df = plot_df.sort_values("kg_per_beställd_svinnblad", ascending=True).tail(10)
            fig = px.bar(plot_df, x="kg_per_beställd_svinnblad", y="enhet_norm", orientation="h",
                         color="kg_per_beställd_svinnblad",
                         color_continuous_scale=["#6172f3", "#f59e0b", "#ef4444"],
                         labels={"kg_per_beställd_svinnblad": "kg/beställd", "enhet_norm": ""},
                         height=320)
            fig.add_vline(x=0.05, line_dash="dash", line_color="#f59e0b", annotation_text="0,05 kg ref.")
            fig.update_layout(showlegend=False, coloraxis_showscale=False, margin=dict(l=0, r=20, t=10, b=10))
            st.plotly_chart(fig, use_container_width=True)
        footnote("Källa: D5 – agg_waste_by_unit.csv. Nyhamnsgården och Solgläntans förskola exkluderade (datakvalitetsproblem).")

    with col_b:
        st.subheader("Prioriterade åtgärder")
        for i, (title, desc, src) in enumerate([
            ("1. Beställningsprecision", "Kullagymnasiet (21,1%), Lerbergsskolan (13,7%) och Bruksskolan (11,9%) har systematisk överbeställning.", "D6"),
            ("2. Avtalstrohet", "Väsbyhemmet (30,0%), Vikhaga (18,4%) och Nyhamnsgården (15,8%) köper mest utanför avtal.", "D7"),
            ("3. Tallrikssvinn", "Skola/gymnasium: 68% tallrikssvinn. Förskola: 34%. Pilottesta serverad förstaportion.", "D1"),
        ], 1):
            colors = ["#fef2f2", "#fffbeb", "#eff6ff"]
            borders = ["#fecaca", "#fde68a", "#bfdbfe"]
            st.markdown(f"""<div style="background:{colors[i-1]};border:1px solid {borders[i-1]};border-radius:8px;padding:12px;margin-bottom:8px;">
                <b style="font-size:13px">{title}</b><br>
                <span style="font-size:12px;color:#475569">{desc}</span><br>
                <span style="font-size:11px;color:#94a3b8">Källa: {src}</span>
            </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("Enheter som kräver uppföljning")
    c1, c2, c3 = st.columns(3)
    for col, enhet, reason, tag in [
        (c1, "Nyhamnsgården", "0,098 kg svinn/beställd portion. Serverade portioner = 0 i svinnbladet.", "Datakvalitet + svinn"),
        (c2, "Kullagymnasiet", "21,1% viktad överbeställning. Vecka 10: 2 580 beställda, 1 557 serverade.", "Beställningsprecision"),
        (c3, "Väsbyhemmet", "30,0% inköp utanför avtal (~679 000 kr/år indikativt).", "Avtalstrohet"),
    ]:
        with col:
            st.markdown(f"""<div style="border:1px solid #e2e8f0;border-radius:10px;padding:16px;background:white;">
                <div style="font-size:13px;font-weight:600">{enhet}</div>
                <div style="font-size:11px;color:#64748b;background:#f1f5f9;border-radius:4px;padding:2px 6px;display:inline-block;margin:4px 0">{tag}</div>
                <div style="font-size:12px;color:#475569;margin-top:4px">{reason}</div>
            </div>""", unsafe_allow_html=True)

# ─── WASTE ANALYSIS ───────────────────────────────────────────────────────────
elif page == "🗑️ Svinnanalys":
    st.title("🗑️ Svinnanalys")
    st.caption("Svinn per enhet och svinnets fördelning i kedjan")

    col_f, _ = st.columns([3, 1])

    st.subheader("Svinn per enhet — kg per beställd portion")
    if "enhet_norm" in waste_df.columns and "kg_per_beställd_svinnblad" in waste_df.columns:
        d = waste_df.copy()
        if selected_vt != "Alla" and "verksamhetstyp" in d.columns:
            d = d[d["verksamhetstyp"] == selected_vt]
        d = d.sort_values("kg_per_beställd_svinnblad", ascending=True)
        anomalies = {"nyhamnsgården", "solgläntans förskola"}
        d["flagged"] = d["enhet_norm"].str.lower().isin(anomalies)
        d["color"] = d.apply(lambda r: "#f59e0b" if r["flagged"] else
                             ("#ef4444" if r["kg_per_beställd_svinnblad"] > 0.045 else "#6172f3"), axis=1)
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=d["kg_per_beställd_svinnblad"], y=d["enhet_norm"], orientation="h",
            marker_color=d["color"].tolist(),
            text=d["enhet_norm"].apply(lambda e: "⚠ datakvalitet" if e.lower() in anomalies else ""),
            textposition="outside", textfont=dict(size=10, color="#f59e0b"),
        ))
        fig.add_vline(x=0.05, line_dash="dash", line_color="#f59e0b", annotation_text="0,05 kg referens")
        fig.update_layout(height=500, margin=dict(l=0, r=80, t=10, b=10), xaxis_title="kg/beställd portion", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("""<div style="display:flex;gap:16px;font-size:12px;color:#64748b;margin-top:4px">
            <span>🔵 Normal</span><span>🟠 Förhöjd (&gt;0,045)</span><span>🔴 Hög (&gt;0,045)</span><span>🟡 Datakvalitetsnot</span>
        </div>""", unsafe_allow_html=True)
        footnote("Källa: D5 – agg_waste_by_unit.csv. Nämnare: beställda portioner. Nyhamnsgården: serverade portioner = 0 (nämnarproblem). Solgläntans förskola: 5 veckors data.")

    st.markdown("---")
    st.subheader("Tallrikssvinnets andel av uppmätt svinn per verksamhetstyp")
    fig2 = go.Figure()
    for _, row in plate_data.iterrows():
        fig2.add_trace(go.Bar(name="Tallrikssvinn", x=[row["verksamhetstyp"]], y=[row["tallrikssvinn"]],
                              marker_color="#6172f3", showlegend=(_ == 0)))
        fig2.add_trace(go.Bar(name="Övrigt svinn", x=[row["verksamhetstyp"]], y=[row["ovrigt"]],
                              marker_color="#e2e8f0", showlegend=(_ == 0)))
    fig2.update_layout(barmode="stack", height=280, yaxis=dict(range=[0, 100], ticksuffix="%"),
                       margin=dict(l=0, r=0, t=10, b=10), legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig2, use_container_width=True)

    c1, c2, c3 = st.columns(3)
    for col, row in zip([c1, c2, c3], plate_data.itertuples()):
        with col:
            st.metric(row.verksamhetstyp, f"{row.tallrikssvinn:.0f}% tallrikssvinn",
                      help=f"{row.obs} enhetsveckor med data")
    st.info("ℹ️ Observerat samband, inte bevisad orsak. Serveringssätt är härlett från verksamhetstyp — inte registrerat som explicit variabel.")
    footnote("Källa: D1 – waste_standardized.csv. Tallrikssvinnets andel av (tallrikssvinn + köks-/serveringssvinn) per enhetsvecka.")

    st.markdown("---")
    st.subheader("Datakvalitetsflaggor")
    for _, row in dq_df.iterrows():
        severity = row.get("severity", "info") if "severity" in dq_df.columns else "info"
        css_class = f"flag-{severity}"
        icon = "🔴" if severity == "high" else "🟡" if severity == "medium" else "🔵"
        enhet = row.get("område", row.get("enhet", "Alla"))
        obs = row.get("observation", row.get("issue", ""))
        st.markdown(f'<div class="{css_class}">{icon} <b>{enhet}</b><br><span style="font-size:12px">{obs}</span></div>', unsafe_allow_html=True)

# ─── ORDERING PRECISION ───────────────────────────────────────────────────────
elif page == "🎯 Beställningsprecision":
    st.title("🎯 Beställningsprecision")
    st.caption("Viktad överbeställning: beställda portioner kontra serverade portioner")

    st.error("**Kullagymnasiet vecka 10** — tydligaste exemplet: **2 580 beställda portioner** och **1 557 serverade portioner** = ca **39,7% överbeställning** räknat mot beställda portioner. *(Källa: D6 – verifierat)*")

    d = ordering_data.copy()
    if selected_vt != "Alla":
        d = d[d["verksamhetstyp"] == selected_vt]
    d = d.sort_values("viktad_pct", ascending=True)
    highlight = {"Kullagymnasiet", "Lerbergsskolan", "Bruksskolan"}
    d["color"] = d["enhet"].apply(lambda e: "#ef4444" if e in highlight else ("#f59e0b" if d[d["enhet"]==e]["viktad_pct"].values[0] > 5 else "#22c55e"))

    fig = go.Figure()
    fig.add_trace(go.Bar(x=d["viktad_pct"], y=d["enhet"], orientation="h",
                         marker_color=d["color"].tolist(), text=d["viktad_pct"].apply(lambda v: f"{v:.1f}%"),
                         textposition="outside"))
    fig.add_vline(x=10, line_dash="dash", line_color="#ef4444", annotation_text="Mål: 10%")
    fig.add_vline(x=5, line_dash="dash", line_color="#22c55e", annotation_text="6-mån: 5%")
    fig.update_layout(height=320, xaxis_title="Viktad överbeställning (%)", yaxis_title="",
                      margin=dict(l=0, r=60, t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)
    footnote("Källa: D6 – claude_overordering_check.csv. Viktad på portionsvolym per vecka. Solgläntans förskola exkluderad.", "verified")

    st.markdown("---")
    st.subheader("Detaljvy")
    d2 = ordering_data.copy()
    if selected_vt != "Alla":
        d2 = d2[d2["verksamhetstyp"] == selected_vt]
    d2["Status"] = d2.apply(lambda r: "🔴 Kritisk" if r["enhet"] in highlight else ("🟡 Förhöjd" if r["viktad_pct"] > 5 else "🟢 OK"), axis=1)
    d2 = d2.rename(columns={"enhet": "Enhet", "verksamhetstyp": "Verksamhetstyp", "viktad_pct": "Viktad %", "max_vecka_pct": "Max vecka %"})
    st.dataframe(d2[["Enhet", "Verksamhetstyp", "Viktad %", "Max vecka %", "Status"]], use_container_width=True, hide_index=True)

# ─── PURCHASE & ECONOMICS ─────────────────────────────────────────────────────
elif page == "🛒 Inköp & ekonomi":
    st.title("🛒 Inköp & ekonomi")
    st.caption("Inköpskostnad per enhet och svinnkostnadsscenario per varugrupp")

    total = purchase_unit_df["total_inköp_kr"].sum() if "total_inköp_kr" in purchase_unit_df.columns else 16912014
    top4 = purchase_unit_df.nlargest(4, "total_inköp_kr")["total_inköp_kr"].sum() if "total_inköp_kr" in purchase_unit_df.columns else 8702000
    scenario = purchase_vg_df["scenario_svinnkostnad_kr"].sum() if "scenario_svinnkostnad_kr" in purchase_vg_df.columns else 401431

    c1, c2, c3 = st.columns(3)
    c1.metric("Total inköpskostnad", f"{total/1_000_000:.1f} Mkr", help="Helår 2025, D2")
    c2.metric("Topp 4 enheters andel", f"{top4/total*100:.0f}%", help="Av total inköpskostnad")
    c3.metric("Scenario svinnkostnad", f"{scenario/1000:.0f} tkr", help="9,9% av inköpskostnad (scenario, D8)")

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Scenario: svinnkostnad per varugrupp")
        if "Varugrupp" in purchase_vg_df.columns and "scenario_svinnkostnad_kr" in purchase_vg_df.columns:
            vg = purchase_vg_df.sort_values("scenario_svinnkostnad_kr", ascending=True).tail(10)
            fig = px.bar(vg, x="scenario_svinnkostnad_kr", y="Varugrupp", orientation="h",
                         color="scenario_svinnkostnad_kr", color_continuous_scale="Purples",
                         labels={"scenario_svinnkostnad_kr": "Scenario (kr)", "Varugrupp": ""},
                         height=320)
            fig.update_layout(showlegend=False, coloraxis_showscale=False, margin=dict(l=0, r=20, t=10, b=10))
            st.plotly_chart(fig, use_container_width=True)
        footnote("Scenario: 9,9% av inköpskostnad. Ej uppmätt per råvara. Källa: D8 – agg_purchase_by_varugrupp.csv.", "scenario")

    with col_b:
        st.subheader("Inköpskoncentration per enhet")
        if "enhet_norm" in purchase_unit_df.columns and "total_inköp_kr" in purchase_unit_df.columns:
            pu = purchase_unit_df.sort_values("total_inköp_kr", ascending=False)
            top7 = pu.head(7)
            rest = pd.DataFrame([{"enhet_norm": "Övriga", "total_inköp_kr": pu.iloc[7:]["total_inköp_kr"].sum()}])
            pie_df = pd.concat([top7, rest])
            fig2 = px.pie(pie_df, values="total_inköp_kr", names="enhet_norm",
                          hole=0.4, height=320,
                          color_discrete_sequence=px.colors.qualitative.Set2)
            fig2.update_layout(margin=dict(l=0, r=0, t=10, b=10))
            st.plotly_chart(fig2, use_container_width=True)
        footnote("Källa: D2 – agg_purchase_by_unit.csv. Inköp som ekonomisk kontext, inte fristående inköpsrevision.", "verified")

    if "Varugrupp" in purchase_vg_df.columns:
        st.markdown("---")
        st.subheader("Topp varugrupper")
        cols_show = [c for c in ["Varugrupp", "total_kr", "total_kg", "kr_per_kg", "scenario_svinnkostnad_kr"] if c in purchase_vg_df.columns]
        st.dataframe(purchase_vg_df[cols_show].head(10), use_container_width=True, hide_index=True)
        footnote("Scenario svinnkostnad = 9,9% av inköpskostnad. Ej uppmätt per råvara. Källa: D8.", "scenario")

# ─── CONTRACT COMPLIANCE ──────────────────────────────────────────────────────
elif page == "📋 Avtalstrohet":
    st.title("📋 Avtalstrohet")
    st.caption("Andel inköp utanför upphandlat avtal per enhet")

    st.warning("**Indikativ avvikelse — inte bekräftad besparing.** En verklig besparing kräver kontroll av artikel, avtal, pris, leveransvillkor och legitimt skäl till avvikelse.")

    c1, c2, c3 = st.columns(3)
    for col, enhet, pct, kr in [(c1, "Väsbyhemmet", 30.0, 678871), (c2, "Vikhaga", 18.4, 191343), (c3, "Nyhamnsgården", 15.8, 164944)]:
        with col:
            st.metric(enhet, f"{pct}% utanför avtal", help=f"Indikativt: {kr:,} kr/år".replace(",", " "))

    st.markdown("---")
    d = contract_df.copy()
    if selected_vt != "Alla" and "verksamhetstyp" in d.columns:
        d = d[d["verksamhetstyp"] == selected_vt]
    if "utanför_avtal_pct" in d.columns and "enhet_norm" in d.columns:
        d = d.sort_values("utanför_avtal_pct", ascending=True)
        highlight = {"väsbyhemmet", "vikhaga", "nyhamnsgården"}
        d["color"] = d["enhet_norm"].str.lower().apply(lambda e: "#ef4444" if e in highlight else ("#f59e0b" if d[d["enhet_norm"].str.lower()==e]["utanför_avtal_pct"].values[0] > 10 else "#6172f3"))
        fig = go.Figure()
        fig.add_trace(go.Bar(x=d["utanför_avtal_pct"], y=d["enhet_norm"], orientation="h",
                             marker_color=d["color"].tolist(),
                             text=d["utanför_avtal_pct"].apply(lambda v: f"{v:.1f}%"), textposition="outside"))
        fig.add_vline(x=10, line_dash="dash", line_color="#f59e0b", annotation_text="10%")
        fig.update_layout(height=420, xaxis_title="Andel utanför avtal (%)", yaxis_title="",
                          margin=dict(l=0, r=60, t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)
        footnote("Källa: D7 – agg_contract_by_unit.csv. Inköpsvärdesviktad andel. Indikativ avvikelse.", "indicative")

        st.markdown("---")
        st.subheader("Detaljvy")
        cols_show = [c for c in ["enhet_norm", "verksamhetstyp", "total_kr", "utanför_avtal_kr", "utanför_avtal_pct"] if c in d.columns]
        st.dataframe(d[cols_show].sort_values("utanför_avtal_pct", ascending=False), use_container_width=True, hide_index=True)

# ─── DATA QUALITY ─────────────────────────────────────────────────────────────
elif page == "⚠️ Datakvalitet":
    st.title("⚠️ Datakvalitet")
    st.caption("Kända dataproblem, nämnarproblem och rekommenderade åtgärder")

    c1, c2, c3 = st.columns(3)
    if "severity" in dq_df.columns:
        c1.metric("🔴 Kritiska", int((dq_df["severity"] == "high").sum()))
        c2.metric("🟡 Medel", int((dq_df["severity"] == "medium").sum()))
        c3.metric("🔵 Info", int((dq_df["severity"] == "info").sum()))

    st.markdown("---")
    for _, row in dq_df.iterrows():
        severity = row.get("severity", "info")
        css_class = f"flag-{severity}"
        icon = "🔴" if severity == "high" else "🟡" if severity == "medium" else "🔵"
        badge = "Kritisk" if severity == "high" else "Medel" if severity == "medium" else "Info"
        enhet = row.get("område", row.get("enhet", "Alla"))
        obs = row.get("observation", row.get("issue", ""))
        rec = row.get("rekommendation", row.get("recommendation", ""))
        st.markdown(f"""<div class="{css_class}">
            {icon} <b>{enhet}</b> <span style="font-size:11px;background:#e2e8f0;padding:1px 6px;border-radius:4px">{badge}</span><br>
            <span style="font-size:12px;color:#475569">{obs}</span><br>
            {"<span style='font-size:11px;color:#22c55e'>✓ Rekommendation: " + rec + "</span>" if rec else ""}
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("Källförteckning")
    sources = [
        ("D1", "waste_standardized.csv", "Matsvinn per enhet och vecka, standardiserat från 21 Excel-filer."),
        ("D2", "agg_purchase_by_unit.csv", "Inköp per enhet, helår 2025, 12 månadsfiler."),
        ("D5", "agg_waste_by_unit.csv", "Aggregerat svinn per enhet med beräknade nyckeltal."),
        ("D6", "claude_overordering_check.csv", "Beställningsprecision: beställda kontra serverade portioner."),
        ("D7", "agg_contract_by_unit.csv", "Inköpsvärdesviktad andel utanför avtal per enhet."),
        ("D8", "agg_purchase_by_varugrupp.csv", "Inköpskostnad per varugrupp, volym och kr/kg."),
        ("D9", "data_quality_findings.csv", "Datakvalitetsfynd från analys av alla 57 Excel-filer."),
    ]
    for sid, fname, desc in sources:
        st.markdown(f"`{sid}` **{fname}** — {desc}")

    st.markdown("---")
    with open("assets/komplett_slutrapport_hoganas_svinnstyrning_2025.pdf", "rb") as f:
        st.download_button("📄 Ladda ned komplett rapport (PDF)", f, file_name="Hoganas_Skolmaltidsanalys_2025.pdf", mime="application/pdf")
