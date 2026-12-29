import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import requests
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Credora | Company Credit Risk Intelligence",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://googleapis.com');

    .stApp {
        background: radial-gradient(circle at 80% 0%, #0F295A 0%, #060E21 50%, #030712 100%);
        color: #F8FAFC;
        font-family: 'Inter', sans-serif;
    }
    section[data-testid="stSidebar"] {
        background-color: #060E22;
        border-right: 1px solid rgba(0, 210, 255, 0.16);
    }
    h1, h2, h3, h4, h5 {
        font-family: 'Poppins', sans-serif !important;
        color: #FFFFFF !important;
        letter-spacing: -0.01em;
    }
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2rem;
        max-width: 1520px;
    }
    .cbi-hero {
        background: linear-gradient(115deg, rgba(13, 34, 74, 0.9) 0%, rgba(7, 18, 43, 0.75) 100%);
        border: 1px solid rgba(0, 210, 255, 0.25);
        border-left: 4px solid #00D2FF;
        border-radius: 14px;
        padding: 18px 22px;
        margin-bottom: 16px;
    }
    .cbi-pill {
        display: inline-block;
        background: rgba(0, 210, 255, 0.14);
        color: #00D2FF;
        font-family: 'Poppins', sans-serif;
        font-size: 0.7rem;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
        border: 1px solid rgba(0, 210, 255, 0.35);
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 6px;
    }
    .cbi-hero-title {
        font-family: 'Poppins', sans-serif;
        font-size: 1.55rem;
        font-weight: 700;
        color: #FFFFFF;
        margin: 0;
    }
    .cbi-hero-desc {
        font-size: 0.85rem;
        color: #94A3B8;
        margin-top: 4px;
    }
    .kpi-card {
        background: rgba(10, 23, 51, 0.88);
        border: 1px solid rgba(56, 189, 248, 0.18);
        border-radius: 12px;
        padding: 14px 12px;
        min-height: 112px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;    
    }
    .kpi-label {
        font-size: 0.66rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        color: #94A3B8;
        margin-bottom: 4px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .kpi-value {
        font-family: 'Poppins', sans-serif;
        font-size: 1.12rem;
        font-weight: 700;
        color: #FFFFFF;
        white-space: nowrap;
    }
    .kpi-sub {
        font-size: 0.74rem;
        font-weight: 500;
        margin-top: 5px;
        color: #38BDF8;
    }
    .kpi-sub.danger { color: #F87171; }
    .kpi-sub.success { color: #34D399; }
    .panel-card {
        background: rgba(9, 20, 46, 0.92);
        border: 1px solid rgba(0, 210, 255, 0.22);
        border-radius: 14px;
        padding: 16px;
        margin-bottom: 14px;
    }
    .panel-title {
        font-family: 'Poppins', sans-serif;
        font-size: 0.84rem;
        font-weight: 700;
        color: #00D2FF;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 10px;
        border-bottom: 1px solid rgba(56, 189, 248, 0.16);
        padding-bottom: 6px;
    }
    .alert-item {
        background: rgba(15, 32, 68, 0.75);
        border-left: 3px solid #EF4444;
        border-radius: 8px;
        padding: 9px 11px;
        margin-bottom: 8px;
    }
    .alert-item.warn { border-left-color: #F59E0B; }
    .alert-head {
        display: flex;
        justify-content: space-between;
        font-size: 0.72rem;
        font-weight: 700;
        color: #F87171;
    }
    .alert-item.warn .alert-head { color: #FBBF24; }
    .alert-comp {
        font-family: 'Poppins', sans-serif;
        font-size: 0.82rem;
        font-weight: 600;
        color: #FFFFFF;
        margin-top: 2px;
    }
    .alert-meta {
        font-size: 0.72rem;
        color: #94A3B8;
        margin-top: 2px;
    }
    .comp-row {
        background: rgba(14, 31, 66, 0.65);
        border-left: 3px solid #00D2FF;
        border-radius: 7px;
        padding: 8px 10px;
        margin-bottom: 8px;
    }
    .comp-name {
        font-family: 'Poppins', sans-serif;
        font-size: 0.8rem;
        font-weight: 600;
        color: #FFFFFF;
    }
    .comp-desc {
        font-size: 0.73rem;
        color: #94A3B8;
    }
    .memo-box {
        background: rgba(12, 28, 60, 0.92);
        border: 1px solid rgba(56, 189, 248, 0.28);
        border-radius: 12px;
        padding: 16px 18px;
        margin-top: 10px;
        margin-bottom: 14px;
    }
    .ai-brief-card {
        background: rgba(11, 26, 56, 0.92);
        border: 1px solid rgba(0, 210, 255, 0.25);
        border-left: 4px solid #38BDF8;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }
    .badge-healthy {
        background: rgba(16, 185, 129, 0.18);
        color: #34D399;
        border: 1px solid #10B981;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 0.74rem;
        font-weight: 700;
    }
    .badge-monitor {
        background: rgba(245, 158, 11, 0.18);
        color: #FBBF24;
        border: 1px solid #F59E0B;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 0.74rem;
        font-weight: 700;
    }
    .badge-watch {
        background: rgba(239, 68, 68, 0.2);
        color: #F87171;
        border: 1px solid #EF4444;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 0.74rem;
        font-weight: 700;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: rgba(10, 23, 51, 0.8);
        padding: 6px;
        border-radius: 10px;
        border: 1px solid rgba(56, 189, 248, 0.16);
    }
    .stTabs [data-baseweb="tab"] {
        font-family: 'Poppins', sans-serif;
        font-size: 0.82rem;
        font-weight: 500;
        color: #94A3B8;
        border-radius: 8px;
        padding: 7px 14px;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #0284C7 0%, #00B4D8 100%) !important;
        color: #FFFFFF !important;
    }
</style>
""", unsafe_allow_html=True)

def get_connection():
    return sqlite3.connect("credora.db", check_same_thread=False)

@st.cache_data(ttl=600)
def load_data():
    conn = get_connection()
    df_company = pd.read_sql("SELECT * FROM dim_company", conn)
    df_rating = pd.read_sql("SELECT * FROM fact_financial_rating", conn)
    df_loans = pd.read_sql("SELECT * FROM fact_corporate_loan", conn)
    conn.close()
    
    dpd_map = {
        "Lancar (0 DPD)": "Current (0 DPD)",
        "1-30 DPD": "1-30 DPD",
        "31-60 DPD": "31-60 DPD",
        "61-90 DPD": "61-90 DPD",
        "> 90 DPD": "> 90 DPD"
    }
    df_loans["dpd_bucket"] = df_loans["dpd_bucket"].replace(dpd_map)
    return df_company, df_rating, df_loans

df_company, df_rating, df_loans = load_data()

with st.sidebar:
    st.markdown("### 🏦 CREDORA")
    st.caption("Company Credit Risk Intelligence")
    st.divider()

    sectors = sorted(df_loans["sector"].dropna().unique().tolist())
    selected_sectors = st.multiselect("Industry Sector", sectors, default=sectors)

    grades = sorted(df_loans["rating_grade"].dropna().unique().tolist())
    selected_grades = st.multiselect("Credit Grade", grades, default=grades)

    facilities = sorted(df_loans["facility_type"].dropna().unique().tolist())
    selected_facilities = st.multiselect("Facility Type", facilities, default=facilities)

    st.divider()
    st.markdown("**Data Ecosystem**")
    st.caption("• Warehouse: `credora.db`\n• 593 Corporate Entities\n• 2,029 Rated Facilities")

filtered_loans = df_loans[
    (df_loans["sector"].isin(selected_sectors)) &
    (df_loans["rating_grade"].isin(selected_grades)) &
    (df_loans["facility_type"].isin(selected_facilities))
].copy()

filtered_ratings = df_rating[
    (df_rating["sector"].isin(selected_sectors)) &
    (df_rating["rating_grade"].isin(selected_grades))
].copy()
st.markdown("""
<div class="cbi-hero">
    <div class="cbi-pill">Credit Intelligence Platform • Enterprise Risk</div>
    <div class="cbi-hero-title">Credora | Company Credit Risk Intelligence</div>
    <div class="cbi-hero-desc">Integrated Data Ecosystem • Advanced Risk Intelligence • Smarter Decisions, Stronger Portfolio</div>
</div>
""", unsafe_allow_html=True)

total_ead = filtered_loans["ead_usd_m"].sum()
total_ecl = filtered_loans["ecl_usd_m"].sum()
ecl_ratio = (total_ecl / total_ead * 100) if total_ead else 0
avg_pd = filtered_loans["pd_score"].mean() * 100
default_rate = filtered_loans["target_default"].mean() * 100
default_count = int(filtered_loans["target_default"].sum())
unique_borrowers = filtered_loans["company_symbol"].nunique()

def render_kpi(col, label, value, sub, sub_class=""):
    col.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub {sub_class}">{sub}</div>
    </div>
    """, unsafe_allow_html=True)

c1, c2, c3, c4, c5 = st.columns(5)
render_kpi(c1, "Total Exposure (EAD)", f"${total_ead:,.2f}M", f"{len(filtered_loans):,} Active Facilities", "success")
render_kpi(c2, "Expected Loss (ECL)", f"${total_ecl:,.2f}M", f"{ecl_ratio:.2f}% of Total EAD", "danger")
render_kpi(c3, "Avg Default Prob (PD)", f"{avg_pd:.2f}%", "Weighted Portfolio Risk")
render_kpi(c4, "Observed Default Rate", f"{default_rate:.2f}%", f"{default_count:,} Defaulted Loans", "danger")
render_kpi(c5, "Rated Borrowers", f"{unique_borrowers:,}", "Corporate Entities")

st.markdown("<br>", unsafe_allow_html=True)

main_left, main_right = st.columns([3.0, 1.15])

with main_right:
    top_risk = filtered_loans.sort_values("ecl_usd_m", ascending=False).head(3)
    alerts_html = '<div class="panel-card"><div class="panel-title">🚨 Live Risk Alerts (Top ECL)</div>'
    for idx, (_, row) in enumerate(top_risk.iterrows()):
        cls = "alert-item" if idx < 2 else "alert-item warn"
        tag = "HIGH RISK EXPOSURE" if idx < 2 else "WATCHLIST SIGNAL"
        alerts_html += f'<div class="{cls}"><div class="alert-head"><span>{tag}</span><span>PD {row["pd_score"]*100:.1f}%</span></div><div class="alert-comp">{row["company_name"][:28]} ({row["company_symbol"]})</div><div class="alert-meta">ECL: ${row["ecl_usd_m"]:,.2f}M • {row["dpd_bucket"]}</div></div>'
    alerts_html += "</div>"
    st.markdown(alerts_html, unsafe_allow_html=True)

    st.markdown("""
    <div class="panel-card">
        <div class="panel-title">⚡ Core Intelligence Modules</div>
        <div class="comp-row">
            <div class="comp-name">📄 Credit Report</div>
            <div class="comp-desc">Comprehensive corporate credit profile & exposure</div>
        </div>
        <div class="comp-row">
            <div class="comp-name">🎯 Bureau Score</div>
            <div class="comp-desc">Structured risk signals (AAA–D & PD scoring)</div>
        </div>
        <div class="comp-row">
            <div class="comp-name">🧬 Risk Attributes</div>
            <div class="comp-desc">Financial liquidity, profitability & leverage ratios</div>
        </div>
        <div class="comp-row">
            <div class="comp-name">📡 Monitoring Signal</div>
            <div class="comp-desc">Early delinquency detection (DPD & NPL >90)</div>
        </div>
        <div class="comp-row" style="margin-bottom:0;">
            <div class="comp-name">📊 Analytics</div>
            <div class="comp-desc">Sector segmentation, ECL modeling & stress testing</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with main_left:
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Portfolio Overview",
        "🏢 Customer 360° & Credit Memo",
        "⚡ Scenario Analysis",
        "🤖 Vanna AI & SQL Explorer"
    ])

    with tab1:
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("##### Expected Credit Loss (ECL) by Sector")
            sector_summary = (
                filtered_loans.groupby("sector", as_index=False)
                .agg(Total_EAD=("ead_usd_m", "sum"), Total_ECL=("ecl_usd_m", "sum"), Default_Rate=("target_default", "mean"))
                .sort_values("Total_ECL", ascending=True)
            )
            fig_sector = px.bar(
                sector_summary, x="Total_ECL", y="sector", orientation="h",
                color="Default_Rate", color_continuous_scale="Tealgrn",
                labels={"Total_ECL": "ECL ($M)", "sector": "", "Default_Rate": "Default Rate"},
                text_auto=".2f"
            )
            fig_sector.update_layout(
                height=350, margin=dict(l=0, r=10, t=10, b=10),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#E2E8F0", size=11)
            )
            st.plotly_chart(fig_sector, use_container_width=True)

        with col_b:
            st.markdown("##### Risk Score Distribution (Rating & PD)")
            rating_order = ['AAA', 'AA', 'A', 'BBB', 'BB', 'B', 'CCC', 'CC', 'C', 'D']
            rating_summary = (
                filtered_loans.groupby("credit_rating", as_index=False)
                .agg(Total_EAD=("ead_usd_m", "sum"), Avg_PD=("pd_score", "mean"))
            )
            rating_summary["Avg_PD_Pct"] = rating_summary["Avg_PD"] * 100
            fig_rating = go.Figure()
            fig_rating.add_trace(go.Bar(x=rating_summary["credit_rating"], y=rating_summary["Total_EAD"], name="EAD ($M)", marker_color="#00D2FF"))
            fig_rating.add_trace(go.Scatter(x=rating_summary["credit_rating"], y=rating_summary["Avg_PD_Pct"], name="Avg PD (%)", yaxis="y2", mode="lines+markers", marker=dict(color="#F87171", size=7), line=dict(width=2.5)))
            fig_rating.update_layout(
                xaxis=dict(categoryorder="array", categoryarray=rating_order),
                yaxis=dict(title="Exposure ($M)", showgrid=True, gridcolor="rgba(148,163,184,0.12)"),
                yaxis2=dict(title="Avg PD (%)", overlaying="y", side="right", showgrid=False),
                legend=dict(orientation="h", y=1.15), height=350, margin=dict(l=0, r=0, t=10, b=10),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter", color="#E2E8F0", size=11)
            )
            st.plotly_chart(fig_rating, use_container_width=True)

        col_c, col_d = st.columns(2)
        with col_c:
            st.markdown("##### Monitoring Signal: Delinquency (DPD)")
            dpd_order = ["Current (0 DPD)", "1-30 DPD", "31-60 DPD", "61-90 DPD", "> 90 DPD"]
            dpd_counts = filtered_loans["dpd_bucket"].value_counts().reindex(dpd_order).fillna(0).reset_index()
            dpd_counts.columns = ["DPD Bucket", "Facility Count"]
            fig_dpd = px.pie(dpd_counts, names="DPD Bucket", values="Facility Count", hole=0.55, color_discrete_sequence=["#0284C7", "#00D2FF", "#FBBF24", "#F97316", "#EF4444"])
            fig_dpd.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)", font=dict(family="Inter", color="#E2E8F0", size=11))
            st.plotly_chart(fig_dpd, use_container_width=True)

        with col_d:
            st.markdown("##### Exposure Breakdown by Facility Type")
            fac_summary = (
                filtered_loans.groupby("facility_type", as_index=False)
                .agg(Facilities=("loan_id", "count"), Total_EAD=("ead_usd_m", "sum"), Total_ECL=("ecl_usd_m", "sum"))
            )
            fig_fac = px.treemap(fac_summary, path=["facility_type"], values="Total_EAD", color="Total_ECL", color_continuous_scale="Blues", hover_data=["Facilities", "Total_ECL"])
            fig_fac.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)", font=dict(family="Inter", color="#E2E8F0", size=11))
            st.plotly_chart(fig_fac, use_container_width=True)

    with tab2:
        st.markdown("##### Corporate Financial Ratios & Automated Credit Profile Memo")
        company_list = sorted(filtered_loans["company_name"].dropna().unique().tolist())
        selected_company = st.selectbox("Select Corporate Borrower:", company_list)

        comp_loans = filtered_loans[filtered_loans["company_name"] == selected_company]
        comp_fin = filtered_ratings[filtered_ratings["company_name"] == selected_company].sort_values("rating_date", ascending=False)

        if not comp_fin.empty:
            latest = comp_fin.iloc[0]
            latest_date = str(latest["rating_date"])[:10]
            rating = latest["credit_rating"]
            grade = latest["rating_grade"]
            agency = latest["rating_agency"]
            cr = float(latest["current_ratio"])
            de = float(latest["debt_to_equity"])
            npm = float(latest["net_profit_margin"]) * 100
            has_severe_dpd = any(comp_loans["dpd_bucket"].isin(["61-90 DPD", "> 90 DPD"]))

            if len(comp_fin) > 1:
                prev = comp_fin.iloc[1]
                prev_rating = prev["credit_rating"]
                prev_date = str(prev["rating_date"])[:10]
                if prev_rating != rating:
                    traj_text = f"Rating transitioned from <b>{prev_rating}</b> ({prev_date}) to <b>{rating}</b> ({latest_date}) by {agency}."
                else:
                    traj_text = f"Rating reaffirmed at <b>{rating}</b> as of <b>{latest_date}</b> by {agency} (unchanged from {prev_date})."
            else:
                traj_text = f"Latest rating recorded at <b>{rating}</b> as of <b>{latest_date}</b> by {agency}."

            if rating in ["CCC", "CC", "C", "D"] or has_severe_dpd:
                badge_html = '<span class="badge-watch">🚨 CLOSEWATCH / HIGH CREDIT ALERT</span>'
                verdict_intro = f"<b>{selected_company} ({latest['company_symbol']})</b> exhibits elevated credit distress signals and is placed on <b>Closewatch</b>. Immediate exposure capping and collateral revaluation are strongly advised."
            elif grade == "Speculative Grade":
                badge_html = '<span class="badge-monitor">⚠️ MODERATE RISK / ACTIVE MONITOR</span>'
                verdict_intro = f"<b>{selected_company} ({latest['company_symbol']})</b> falls under <b>Speculative Grade ({rating})</b>, indicating heightened sensitivity to macroeconomic volatility. Quarterly financial surveillance is recommended."
            else:
                badge_html = '<span class="badge-healthy">✅ HEALTHY / INVESTMENT GRADE</span>'
                verdict_intro = f"<b>{selected_company} ({latest['company_symbol']})</b> demonstrates solid creditworthiness under <b>Investment Grade ({rating})</b>, supported by reliable debt-servicing capacity."

            if cr >= 1.5:
                liq_text = f"Strong short-term liquidity buffer with a <b>Current Ratio of {cr:.2f}x</b> (comfortably above the 1.50x benchmark)."
            elif cr >= 1.0:
                liq_text = f"Adequate short-term liquidity with a <b>Current Ratio of {cr:.2f}x</b>, sufficient to cover immediate obligations."
            else:
                liq_text = f"Tight liquidity warning: <b>Current Ratio stands at {cr:.2f}x</b> (< 1.00x), indicating short-term liabilities exceed current assets."

            if de < 1.0:
                lev_text = f"Conservative capital structure with a low <b>Debt-to-Equity ratio of {de:.2f}x</b>, providing strong solvency resilience."
            elif de <= 2.5:
                lev_text = f"Balanced financial leverage with a <b>Debt-to-Equity ratio of {de:.2f}x</b> within standard corporate tolerance."
            else:
                lev_text = f"Aggressive leverage profile: <b>Debt-to-Equity is elevated at {de:.2f}x</b>, increasing refinancing and solvency pressure."

            memo_html = (
                f"<div class='memo-box'>"
                f"<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;'>"
                f"<span style='font-family:Poppins,sans-serif;font-weight:700;color:#00D2FF;font-size:0.9rem;'>📋 AUTOMATED EXECUTIVE CREDIT MEMO</span>{badge_html}</div>"
                f"<p style='font-size:0.86rem;color:#F1F5F9;margin-bottom:6px;'>{verdict_intro}</p>"
                f"<ul style='font-size:0.83rem;color:#CBD5E1;margin-bottom:0;padding-left:18px;'>"
                f"<li><b>Latest Rating Update:</b> {traj_text}</li>"
                f"<li><b>Liquidity Assessment:</b> {liq_text}</li>"
                f"<li><b>Leverage & Profitability:</b> {lev_text} Net Profit Margin stands at <b>{npm:.2f}%</b>.</li>"
                f"</ul></div>"
            )
            st.markdown(memo_html, unsafe_allow_html=True)

            b1, b2, b3, b4 = st.columns(4)
            render_kpi(b1, "Ticker Symbol", latest["company_symbol"], latest["sector"])
            render_kpi(b2, "Bureau Rating", rating, f"{agency} ({latest_date})")
            render_kpi(b3, "Current Ratio", f"{cr:.2f}x", "Liquidity Coverage")
            render_kpi(b4, "Debt-to-Equity", f"{de:.2f}x", "Financial Leverage")

            st.markdown("<br>", unsafe_allow_html=True)
            c_radar, c_table = st.columns([1.0, 1.35])

            with c_radar:
                st.markdown("##### Credit Profile Radar")
                categories = ['Liquidity', 'Profitability', 'ROA Strength', 'ROE Strength', 'Solvency']
                vals = [
                    min(max(cr / 3.0 * 100, 10), 100),
                    min(max((latest['net_profit_margin'] + 0.1) * 200, 10), 100),
                    min(max((latest['roa'] + 0.05) * 400, 10), 100),
                    min(max((latest['roe'] + 0.1) * 200, 10), 100),
                    min(max((1 - min(latest['debt_ratio'], 1)) * 100, 10), 100)
                ]
                fig_radar = go.Figure(go.Scatterpolar(
                    r=vals + [vals[0]],
                    theta=categories + [categories[0]],
                    fill='toself',
                    fillcolor='rgba(0, 210, 255, 0.22)',
                    line=dict(color='#00D2FF', width=2)
                ))
                fig_radar.update_layout(
                    polar=dict(
                        bgcolor='rgba(10, 23, 51, 0.5)',
                        radialaxis=dict(visible=True, range=[0, 100], showticklabels=False, gridcolor='rgba(148,163,184,0.2)'),
                        angularaxis=dict(gridcolor='rgba(148,163,184,0.2)', color='#E2E8F0')
                    ),
                    showlegend=False, height=300, margin=dict(l=30, r=30, t=20, b=20),
                    paper_bgcolor='rgba(0,0,0,0)'
                )
                st.plotly_chart(fig_radar, use_container_width=True)

            with c_table:
                st.markdown("##### Active Credit Facilities")
                st.dataframe(
                    comp_loans[["loan_id", "facility_type", "ead_usd_m", "pd_score", "lgd", "ecl_usd_m", "dpd_bucket"]],
                    use_container_width=True,
                    hide_index=True
                )

    with tab3:
        st.markdown("##### ⚡ Portfolio Stress Testing & Macroeconomic Scenario Analysis")
        st.caption("Simulate macroeconomic shocks on Probability of Default (PD) and Expected Credit Loss (ECL) across your active portfolio.")

        s_col1, s_col2 = st.columns(2)
        with s_col1:
            pd_shock = st.slider("PD Shock Multiplier (Macro Downturn %):", min_value=0, max_value=100, value=25, step=5)
        with s_col2:
            lgd_shock = st.slider("LGD Haircut Increase (Collateral Drop %):", min_value=0, max_value=50, value=10, step=5)

        stressed_pd = (filtered_loans["pd_score"] * (1 + pd_shock / 100)).clip(upper=1.0)
        stressed_lgd = (filtered_loans["lgd"] * (1 + lgd_shock / 100)).clip(upper=1.0)
        stressed_ecl = (filtered_loans["ead_usd_m"] * stressed_pd * stressed_lgd).sum()
        ecl_delta = stressed_ecl - total_ecl
        ecl_delta_pct = (ecl_delta / total_ecl * 100) if total_ecl else 0

        sc1, sc2, sc3 = st.columns(3)
        render_kpi(sc1, "Baseline ECL", f"${total_ecl:,.2f}M", "Current Portfolio ECL")
        render_kpi(sc2, "Stressed ECL", f"${stressed_ecl:,.2f}M", f"+${ecl_delta:,.2f}M Additional Loss", "danger")
        render_kpi(sc3, "ECL Loss Impact", f"+{ecl_delta_pct:.2f}%", f"Under +{pd_shock}% PD / +{lgd_shock}% LGD Shock", "danger")

        st.markdown("<br>", unsafe_allow_html=True)
        stress_df = pd.DataFrame({
            "Scenario": ["Baseline Portfolio", "Moderate Downturn (+15% PD)", "Interest Rate Hike (+30% PD)", "Custom Active Shock"],
            "PD Impact": ["0.0%", "+15.0%", "+30.0%", f"+{pd_shock}%"],
            "Projected ECL ($M)": [
                round(total_ecl, 2),
                round((filtered_loans["ead_usd_m"] * (filtered_loans["pd_score"] * 1.15).clip(upper=1.0) * filtered_loans["lgd"]).sum(), 2),
                round((filtered_loans["ead_usd_m"] * (filtered_loans["pd_score"] * 1.30).clip(upper=1.0) * filtered_loans["lgd"]).sum(), 2),
                round(stressed_ecl, 2)
            ]
        })
        st.dataframe(stress_df, use_container_width=True, hide_index=True)

    with tab4:
        sub_ai, sub_sql = st.tabs(["🤖 Credora AI Risk Analyst", "🗄️ Live SQL Query Console"])

        def render_company_deep_brief(symbols_list):
            sector_keywords = {
                "Technology": "innovation-driven enterprise specializing in software, hardware, and scalable digital platforms with high operating margins",
                "Health Care": "biopharmaceutical and medical services operator characterized by R&D intensity, patent cycles, and resilient demand",
                "Energy": "capital-intensive oil, gas, and energy infrastructure producer sensitive to global commodity price fluctuations",
                "Financials": "regulated financial institution focused on capital intermediation, asset management, and credit underwriting",
                "Consumer Discretionary": "cyclical retail and consumer-facing brand driven by household spending power and inventory turnover",
                "Consumer Staples": "defensive producer of essential household goods supported by stable recurring cash flows",
                "Industrials": "manufacturing, aerospace, and logistics enterprise anchored by long-term capital contracts and supply-chain scale",
                "Materials": "commodity, chemical, and raw-material supplier exposed to industrial demand and input cost cycles",
                "Utilities": "regulated power and utility infrastructure provider generating predictable cash flows with higher structural debt",
                "Communication Services": "telecom and digital media operator combining recurring subscription revenues with high network capex",
                "Real Estate": "commercial property and REIT operator reliant on rental yields, occupancy rates, and interest-rate conditions"
            }

            st.markdown("##### 🔍 Automated Corporate Deep-Dive Brief (Profile • Agency & Facilities • Anomaly Diagnosis)")
            for sym in symbols_list[:3]:
                c_rat = df_rating[df_rating["company_symbol"] == sym].sort_values("rating_date", ascending=False)
                c_ln = df_loans[df_loans["company_symbol"] == sym]
                if c_rat.empty or c_ln.empty:
                    continue

                latest_r = c_rat.iloc[0]
                cname = latest_r["company_name"]
                sec = latest_r["sector"]
                rtg = latest_r["credit_rating"]
                grd = latest_r["rating_grade"]
                agcy = latest_r["rating_agency"]
                cr_val = float(latest_r["current_ratio"])
                de_val = float(latest_r["debt_to_equity"])
                npm_val = float(latest_r["net_profit_margin"]) * 100

                fac_list = sorted(c_ln["facility_type"].dropna().unique().tolist())
                fac_str = ", ".join(fac_list)
                tot_exp = c_ln["ead_usd_m"].sum()
                kw_desc = sector_keywords.get(sec, "established corporate issuer operating across core commercial markets")
                if grd == "Investment Grade" and cr_val < 1.2:
                    anomaly_note = (
                        f"<b>⚠️ Anomaly Detected ({rtg} Rating vs. Low Current Ratio {cr_val:.2f}x):</b> Despite a tight short-term liquidity ratio (&lt; 1.20x), "
                        f"{agcy} maintains an Investment Grade <b>{rtg}</b> rating because the company operates with rapid cash conversion cycles, "
                        f"strong operating cash flow ({npm_val:.1f}% net margin), and reliable access to revolving credit lines—reducing reliance on idle current assets."
                    )
                elif grd == "Investment Grade" and de_val > 2.5:
                    anomaly_note = (
                        f"<b>⚠️ Anomaly Detected ({rtg} Rating vs. High Leverage {de_val:.2f}x):</b> Although Debt-to-Equity is elevated (&gt; 2.50x), "
                        f"{agcy} assigns <b>{rtg}</b> due to predictable recurring revenues in the {sec} sector and strong interest-coverage capacity."
                    )
                elif grd == "Speculative Grade" and cr_val >= 1.5:
                    anomaly_note = (
                        f"<b>⚠️ Anomaly Detected ({rtg} Rating vs. High Current Ratio {cr_val:.2f}x):</b> While short-term liquidity appears strong ({cr_val:.2f}x), "
                        f"{agcy} keeps the issuer at <b>{rtg}</b> due to structural long-term debt burdens (D/E: {de_val:.2f}x), earnings volatility, or defensive cash hoarding ahead of debt maturities."
                    )
                else:
                    anomaly_note = (
                        f"<b>✅ Ratio-to-Rating Alignment:</b> Current Ratio (<b>{cr_val:.2f}x</b>) and Debt-to-Equity (<b>{de_val:.2f}x</b>) are consistent "
                        f"with {agcy}'s <b>{rtg} ({grd})</b> credit assessment."
                    )

                card_html = (
                    f"<div class='ai-brief-card'>"
                    f"<div style='font-family:Poppins,sans-serif;font-weight:700;color:#00D2FF;font-size:0.9rem;margin-bottom:4px;'>🏢 {cname} ({sym}) — {sec}</div>"
                    f"<div style='font-size:0.83rem;color:#E2E8F0;margin-bottom:4px;'><b>• Company Profile:</b> {cname} is a {sec} company and {kw_desc}.</div>"
                    f"<div style='font-size:0.83rem;color:#E2E8F0;margin-bottom:4px;'><b>• Rating Agency & Credit Facilities:</b> Rated <b>{rtg}</b> by <b>{agcy}</b> | Active Facilities: <b>{fac_str}</b> (Total Exposure: <b>${tot_exp:,.2f}M</b> across {len(c_ln)} facilities).</div>"
                    f"<div style='font-size:0.83rem;color:#CBD5E1;'>• {anomaly_note}</div>"
                    f"</div>"
                )
                st.markdown(card_html, unsafe_allow_html=True)

        with sub_ai:
            ollama_online = False
            try:
                r = requests.get("http://localhost:11434/api/tags", timeout=1.2)
                if r.status_code == 200:
                    ollama_online = True
            except Exception:
                ollama_online = False

            if ollama_online:
                st.success("🟢 **Engine Status: Vanna AI + Local Ollama (`qwen2.5-coder:3b`) Active** — Natural Language Text-to-SQL + Deep Corporate Credit Diagnosis Ready!")
            else:
                st.info("🔵 **Engine Status: Cloud Analytical Fallback Mode** — Local Ollama offline (standard on Streamlit Cloud). Built-in SQL & Corporate Credit Diagnosis active.")

            quick_prompts = [
                "Show top 5 riskiest credit facilities by ECL with company details",
                "Find Investment Grade companies (AAA to BBB) that have low Current Ratio below 1.2",
                "Which sector has the highest Expected Credit Loss (ECL)?",
                "Show Health Care companies with Debt to Equity above 2.0"
            ]
            selected_prompt = st.selectbox("Quick Insight Prompts:", ["(Custom Question)"] + quick_prompts)
            user_query = st.text_input("Ask Credora AI Risk Analyst:", value="" if selected_prompt == "(Custom Question)" else selected_prompt)

            if st.button("Analyze with Credora AI", type="primary") and user_query.strip():
                used_vanna = False
                result_df = None

                if ollama_online:
                    try:
                        from vanna.ollama import Ollama
                        from vanna.chromadb import ChromaDB_VectorStore

                        class CredoraVanna(ChromaDB_VectorStore, Ollama):
                            def __init__(self, config=None):
                                ChromaDB_VectorStore.__init__(self, config=config)
                                Ollama.__init__(self, config=config)

                        @st.cache_resource
                        def init_vanna():
                            vn = CredoraVanna(config={"model": "qwen2.5-coder:3b"})
                            vn.connect_to_sqlite("credora.db")
                            vn.train(ddl="CREATE TABLE dim_company (company_symbol TEXT, company_name TEXT, sector TEXT); CREATE TABLE fact_corporate_loan (company_symbol TEXT, company_name TEXT, sector TEXT, credit_rating TEXT, rating_grade TEXT, rating_date TIMESTAMP, cohort_year TEXT, loan_id TEXT, facility_type TEXT, ead_usd_m REAL, pd_score REAL, lgd REAL, ecl_usd_m REAL, target_default INTEGER, dpd_bucket TEXT); CREATE TABLE fact_financial_rating (credit_rating TEXT, company_name TEXT, company_symbol TEXT, rating_agency TEXT, rating_date TIMESTAMP, sector TEXT, current_ratio REAL, quick_ratio REAL, cash_ratio REAL, net_profit_margin REAL, roa REAL, roe REAL, debt_to_equity REAL, debt_ratio REAL, rating_grade TEXT);")
                            vn.train(question="Show top 5 riskiest credit facilities by ECL", sql="SELECT loan_id, company_symbol, company_name, sector, credit_rating, facility_type, ead_usd_m, pd_score, ecl_usd_m, dpd_bucket FROM fact_corporate_loan ORDER BY ecl_usd_m DESC LIMIT 5;")
                            vn.train(question="Find Investment Grade companies with low Current Ratio below 1.2", sql="SELECT DISTINCT company_symbol, company_name, sector, credit_rating, rating_agency, current_ratio, debt_to_equity FROM fact_financial_rating WHERE rating_grade = 'Investment Grade' AND current_ratio < 1.2 ORDER BY current_ratio ASC LIMIT 10;")
                            return vn
                        vn = init_vanna()
                        with st.spinner("Vanna + Ollama (`qwen2.5-coder:3b`) is generating SQL & diagnosing companies..."):
                            generated_sql = vn.generate_sql(user_query)
                            st.code(generated_sql, language="sql")
                            result_df = vn.run_sql(generated_sql)
                            st.dataframe(result_df, use_container_width=True, hide_index=True)
                            used_vanna = True
                    except Exception as vn_err:
                        st.warning(f"Vanna fallback triggered: {vn_err}")

                if not used_vanna:
                    q = user_query.lower()
                    if "anomaly" in q or "current" in q or "low" in q or "aa" in q:
                        result_df = filtered_ratings[
                            (filtered_ratings["rating_grade"] == "Investment Grade") &
                            (filtered_ratings["current_ratio"] < 1.2)
                        ][["company_symbol", "company_name", "sector", "credit_rating", "rating_agency", "current_ratio", "debt_to_equity"]].drop_duplicates(subset=["company_symbol"]).sort_values("current_ratio").head(10)
                        st.warning("AI Anomaly Scan: Investment Grade issuers with tight short-term liquidity (Current Ratio < 1.20x):")
                        st.dataframe(result_df, use_container_width=True, hide_index=True)
                    elif "debt" in q or "health" in q:
                        result_df = filtered_ratings[filtered_ratings["debt_to_equity"] > 2.0][
                            ["company_symbol", "company_name", "sector", "credit_rating", "rating_agency", "current_ratio", "debt_to_equity"]
                        ].drop_duplicates(subset=["company_symbol"]).sort_values("debt_to_equity", ascending=False).head(10)
                        st.info("AI Insight: High-leverage corporate borrowers (Debt-to-Equity > 2.0x):")
                        st.dataframe(result_df, use_container_width=True, hide_index=True)
                    elif "sector" in q:
                        result_df = filtered_loans.groupby("sector", as_index=False).agg(
                            Facilities=("loan_id", "count"),
                            Total_EAD_M=("ead_usd_m", "sum"),
                            Total_ECL_M=("ecl_usd_m", "sum"),
                            Default_Rate_Pct=("target_default", lambda x: round(x.mean() * 100, 2))
                        ).sort_values("Total_ECL_M", ascending=False)
                        top_sec = result_df.iloc[0]
                        st.success(f"AI Insight: **{top_sec['sector']}** leads Expected Credit Loss at **${top_sec['Total_ECL_M']:,.2f}M**.")
                        st.dataframe(result_df, use_container_width=True, hide_index=True)
                        top_syms = filtered_loans[filtered_loans["sector"] == top_sec["sector"]].sort_values("ecl_usd_m", ascending=False)["company_symbol"].unique().tolist()
                        render_company_deep_brief(top_syms)
                    else:
                        result_df = filtered_loans.sort_values("ecl_usd_m", ascending=False).head(10)[
                            ["loan_id", "company_symbol", "company_name", "sector", "credit_rating", "facility_type", "ead_usd_m", "pd_score", "ecl_usd_m", "dpd_bucket"]
                        ]
                        st.warning("AI Insight: Top highest-risk facilities ranked by Expected Credit Loss (ECL):")
                        st.dataframe(result_df, use_container_width=True, hide_index=True)

                if result_df is not None and not result_df.empty:
                    detected_syms = []
                    if "company_symbol" in result_df.columns:
                        detected_syms = result_df["company_symbol"].dropna().unique().tolist()
                    elif "company_name" in result_df.columns:
                        names = result_df["company_name"].dropna().unique().tolist()
                        detected_syms = df_company[df_company["company_name"].isin(names)]["company_symbol"].unique().tolist()
                    if detected_syms:
                        render_company_deep_brief(detected_syms)

        with sub_sql:
            default_sql = "SELECT sector, rating_grade, COUNT(loan_id) AS total_facilities, ROUND(SUM(ead_usd_m), 2) AS total_ead_usd_m, ROUND(SUM(ecl_usd_m), 2) AS total_ecl_usd_m, ROUND(AVG(pd_score) * 100, 2) AS avg_pd_pct FROM fact_corporate_loan GROUP BY sector, rating_grade ORDER BY total_ecl_usd_m DESC;"
            sql_input = st.text_area("SQL Query:", value=default_sql, height=140)
            if st.button("Execute SQL Query"):
                if not sql_input.strip().lower().startswith("select"):
                    st.error("Security Policy: Only SELECT queries are permitted in the dashboard explorer.")
                else:
                    try:
                        conn = get_connection()
                        df_sql = pd.read_sql(sql_input, conn)
                        conn.close()
                        st.success(f"Query returned {len(df_sql)} rows.")
                        st.dataframe(df_sql, use_container_width=True, hide_index=True)
                    except Exception as sql_err:
                        st.error(f"SQL Execution Error: {sql_err}")
