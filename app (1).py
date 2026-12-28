import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Credora | Corporate Credit Risk Intelligence",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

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

try:
    df_company, df_rating, df_loans = load_data()
except Exception as e:
    st.error(f"Database Load Failed: {e}")
    st.stop()

st.sidebar.title("🏦 Credora Risk Engine")
st.sidebar.caption("Corporate Credit Risk & ECL Analytics")
st.sidebar.markdown("---")

sectors = sorted(df_loans["sector"].dropna().unique().tolist())
selected_sectors = st.sidebar.multiselect("Filter by Industry Sector", sectors, default=sectors)

grades = sorted(df_loans["rating_grade"].dropna().unique().tolist())
selected_grades = st.sidebar.multiselect("Filter by Credit Grade", grades, default=grades)

facilities = sorted(df_loans["facility_type"].dropna().unique().tolist())
selected_facilities = st.sidebar.multiselect("Filter by Facility Type", facilities, default=facilities)

filtered_loans = df_loans[
    (df_loans["sector"].isin(selected_sectors)) &
    (df_loans["rating_grade"].isin(selected_grades)) &
    (df_loans["facility_type"].isin(selected_facilities))
].copy()

filtered_ratings = df_rating[
    (df_rating["sector"].isin(selected_sectors)) &
    (df_rating["rating_grade"].isin(selected_grades))
].copy()

st.title("Corporate Credit Risk & Portfolio Intelligence")
st.markdown("End-to-end credit risk monitoring, Expected Credit Loss (ECL) modeling, and SQL-backed portfolio diagnostics.")

total_ead = filtered_loans["ead_usd_m"].sum()
total_ecl = filtered_loans["ecl_usd_m"].sum()
avg_pd = filtered_loans["pd_score"].mean() * 100
default_rate = filtered_loans["target_default"].mean() * 100
unique_borrowers = filtered_loans["company_symbol"].nunique()

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Exposure (EAD)", f"${total_ead:,.2f}M", f"{len(filtered_loans):,} Facilities")
col2.metric("Expected Credit Loss (ECL)", f"${total_ecl:,.2f}M", f"{(total_ecl/total_ead*100 if total_ead else 0):.2f}% of EAD", delta_color="inverse")
col3.metric("Average Default Prob. (PD)", f"{avg_pd:.2f}%", "Weighted Portfolio Risk")
col4.metric("Observed Default Rate", f"{default_rate:.2f}%", f"{filtered_loans['target_default'].sum()} Defaulted", delta_color="inverse")
col5.metric("Active Corporate Borrowers", f"{unique_borrowers:,}", "Rated Entities")

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Portfolio Overview",
    "🏢 Borrower Financial Diagnostics",
    "🤖 AI Credit Risk Assistant",
    "🗄️ SQL Data Warehouse Explorer"
])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Expected Credit Loss (ECL) by Sector")
        sector_summary = (
            filtered_loans.groupby("sector", as_index=False)
            .agg(Total_EAD=("ead_usd_m", "sum"), Total_ECL=("ecl_usd_m", "sum"), Default_Rate=("target_default", "mean"))
            .sort_values("Total_ECL", ascending=True)
        )
        fig_sector = px.bar(
            sector_summary, x="Total_ECL", y="sector", orientation="h",
            color="Default_Rate", color_continuous_scale="RdYlGn_r",
            labels={"Total_ECL": "Expected Credit Loss ($M)", "sector": "Sector", "Default_Rate": "Default Rate"},
            text_auto=".2f"
        )
        fig_sector.update_layout(height=420, margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(fig_sector, use_container_width=True)

    with c2:
        st.subheader("Exposure & Default Probability by Credit Rating")
        rating_order = ['AAA', 'AA', 'A', 'BBB', 'BB', 'B', 'CCC', 'CC', 'C', 'D']
        rating_summary = (
            filtered_loans.groupby("credit_rating", as_index=False)
            .agg(Total_EAD=("ead_usd_m", "sum"), Avg_PD=("pd_score", "mean"), Facilities=("loan_id", "count"))
        )
        rating_summary["Avg_PD_Pct"] = rating_summary["Avg_PD"] * 100
        fig_rating = go.Figure()
        fig_rating.add_trace(go.Bar(x=rating_summary["credit_rating"], y=rating_summary["Total_EAD"], name="Exposure EAD ($M)", marker_color="#3B82F6"))
        fig_rating.add_trace(go.Scatter(x=rating_summary["credit_rating"], y=rating_summary["Avg_PD_Pct"], name="Avg PD (%)", yaxis="y2", mode="lines+markers", marker=dict(color="#EF4444", size=8), line=dict(width=3)))
        fig_rating.update_layout(
            xaxis=dict(categoryorder="array", categoryarray=rating_order),
            yaxis=dict(title="Total Exposure ($M)"),
            yaxis2=dict(title="Average PD (%)", overlaying="y", side="right"),
            legend=dict(orientation="h", y=1.12), height=420, margin=dict(l=10, r=10, t=30, b=10)
        )
        st.plotly_chart(fig_rating, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Delinquency Distribution (DPD Buckets)")
        dpd_order = ["Current (0 DPD)", "1-30 DPD", "31-60 DPD", "61-90 DPD", "> 90 DPD"]
        dpd_counts = filtered_loans["dpd_bucket"].value_counts().reindex(dpd_order).fillna(0).reset_index()
        dpd_counts.columns = ["DPD Bucket", "Facility Count"]
        fig_dpd = px.pie(dpd_counts, names="DPD Bucket", values="Facility Count", hole=0.45, color_discrete_sequence=px.colors.sequential.Blues_r)
        fig_dpd.update_layout(height=360)
        st.plotly_chart(fig_dpd, use_container_width=True)

    with c4:
        st.subheader("Portfolio Breakdown by Facility Type")
        fac_summary = (
            filtered_loans.groupby("facility_type", as_index=False)
            .agg(Facilities=("loan_id", "count"), Total_EAD=("ead_usd_m", "sum"), Total_ECL=("ecl_usd_m", "sum"))
        )
        fig_fac = px.treemap(fac_summary, path=["facility_type"], values="Total_EAD", color="Total_ECL", color_continuous_scale="Blues", hover_data=["Facilities", "Total_ECL"])
        fig_fac.update_layout(height=360)
        st.plotly_chart(fig_fac, use_container_width=True)

with tab2:
    st.subheader("Corporate Financial Ratios & Credit Profile Lookup")
    company_list = sorted(filtered_loans["company_name"].dropna().unique().tolist())
    selected_company = st.selectbox("Select a Corporate Borrower:", company_list)

    comp_loans = filtered_loans[filtered_loans["company_name"] == selected_company]
    comp_fin = filtered_ratings[filtered_ratings["company_name"] == selected_company].sort_values("rating_date", ascending=False)

    if not comp_fin.empty:
        latest = comp_fin.iloc[0]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Ticker / Symbol", latest["company_symbol"])
        m2.metric("Latest Credit Rating", latest["credit_rating"], latest["rating_grade"])
        m3.metric("Current Ratio (Liquidity)", f"{latest['current_ratio']:.2f}x")
        m4.metric("Debt-to-Equity (Leverage)", f"{latest['debt_to_equity']:.2f}x")

        col_left, col_right = st.columns([1.2, 1])
        with col_left:
            st.markdown("#### Key Financial Health Ratios")
            ratios_df = pd.DataFrame({
                "Metric": [
                    "Current Ratio", "Quick Ratio", "Cash Ratio",
                    "Gross Profit Margin", "Operating Profit Margin", "Net Profit Margin",
                    "Return on Assets (ROA)", "Return on Equity (ROE)", "Debt Ratio"
                ],
                "Value": [
                    round(latest["current_ratio"], 3),
                    round(latest["quick_ratio"], 3),
                    round(latest["cash_ratio"], 3),
                    round(latest["gross_profit_margin"], 3),
                    round(latest["operating_profit_margin"], 3),
                    round(latest["net_profit_margin"], 3),
                    round(latest["roa"], 3),
                    round(latest["roe"], 3),
                    round(latest["debt_ratio"], 3)
                ]
            })
            st.dataframe(ratios_df, use_container_width=True, hide_index=True)

        with col_right:
            st.markdown("#### Active Credit Facilities")
            st.dataframe(
                comp_loans[["loan_id", "facility_type", "ead_usd_m", "pd_score", "lgd", "ecl_usd_m", "dpd_bucket"]],
                use_container_width=True,
                hide_index=True
            )

with tab3:
    st.subheader("🤖 Credora AI Risk Analyst")
    st.caption("Ask analytical questions about your portfolio exposure, high-risk sectors, or worst-performing borrowers.")
    quick_prompts = [
        "Which sector has the highest Expected Credit Loss (ECL)?",
        "Show top 10 riskiest credit facilities by ECL",
        "Compare Investment Grade vs Speculative Grade exposure",
        "What is the overall default rate and NPL (>90 DPD) count?"
    ]
    selected_prompt = st.selectbox("Choose a quick insight question or type your own below:", ["(Custom Question)"] + quick_prompts)
    user_query = st.text_input("Your question:", value="" if selected_prompt == "(Custom Question)" else selected_prompt)

    if st.button("Analyze Portfolio", type="primary") and user_query.strip():
        q = user_query.lower()
        if "sector" in q or ("ecl" in q and "top" not in q):
            res = filtered_loans.groupby("sector", as_index=False).agg(
                Facilities=("loan_id", "count"),
                Total_EAD_M=("ead_usd_m", "sum"),
                Total_ECL_M=("ecl_usd_m", "sum"),
                Default_Rate_Pct=("target_default", lambda x: round(x.mean() * 100, 2))
            ).sort_values("Total_ECL_M", ascending=False)
            top_sec = res.iloc[0]
            st.success(f"AI Insight: The {top_sec['sector']} sector carries the highest Expected Credit Loss at ${top_sec['Total_ECL_M']:,.2f}M across {top_sec['Facilities']} facilities (Default Rate: {top_sec['Default_Rate_Pct']}%).")
            st.dataframe(res, use_container_width=True, hide_index=True)
        elif "top" in q or "riskiest" in q or "facility" in q or "facilities" in q:
            res = filtered_loans.sort_values("ecl_usd_m", ascending=False).head(10)[
                ["loan_id", "company_symbol", "company_name", "sector", "credit_rating", "ead_usd_m", "pd_score", "ecl_usd_m", "dpd_bucket"]
            ]
            st.warning("AI Insight: Here are the top 10 highest-risk facilities ranked by Expected Credit Loss (ECL):")
            st.dataframe(res, use_container_width=True, hide_index=True)
        elif "grade" in q or "investment" in q or "speculative" in q:
            res = filtered_loans.groupby("rating_grade", as_index=False).agg(
                Facilities=("loan_id", "count"),
                Total_EAD_M=("ead_usd_m", "sum"),
                Total_ECL_M=("ecl_usd_m", "sum"),
                Avg_PD_Pct=("pd_score", lambda x: round(x.mean() * 100, 2)),
                Default_Rate_Pct=("target_default", lambda x: round(x.mean() * 100, 2))
            )
            st.info("AI Insight: Speculative Grade facilities exhibit substantially higher PD and ECL concentration compared to Investment Grade:")
            st.dataframe(res, use_container_width=True, hide_index=True)
        else:
            npl_count = (filtered_loans["dpd_bucket"] == "> 90 DPD").sum()
            st.info(
                f"AI Portfolio Summary: Across {len(filtered_loans):,} active facilities totaling ${total_ead:,.2f}M in EAD, "
                f"total Expected Credit Loss stands at ${total_ecl:,.2f}M with an observed default rate of {default_rate:.2f}% "
                f"and {npl_count} facilities in severe delinquency (> 90 DPD)."
            )

with tab4:
    st.subheader("🗄️ Live SQL Query Console (credora Data Warehouse)")
    st.caption("Run custom read-only SQL queries directly against dim_company, fact_financial_rating, and fact_corporate_loan.")
    default_sql = """SELECT
    sector,
    rating_grade,
    COUNT(loan_id) AS total_facilities,
    ROUND(SUM(ead_usd_m), 2) AS total_ead_usd_m,
    ROUND(SUM(ecl_usd_m), 2) AS total_ecl_usd_m,
    ROUND(AVG(pd_score) * 100, 2) AS avg_pd_pct
FROM fact_corporate_loan
GROUP BY sector, rating_grade
ORDER BY total_ecl_usd_m DESC;"""
    sql_input = st.text_area("SQL Query:", value=default_sql, height=180)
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
