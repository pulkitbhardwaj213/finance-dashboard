# ===============================================
# 📊 Finance Company Interactive Dashboard (Python + Streamlit + Plotly)
# Author: Pulkit Bhardwaj
# Company: SK Finance
# ===============================================

import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------
# APP CONFIGURATION
# -----------------------------
st.set_page_config(page_title="Finance Company Dashboard", page_icon="💼", layout="wide")

# -----------------------------
# TITLE AND DESCRIPTION
# -----------------------------
st.title("💼 Finance Company Daily Performance Dashboard")
st.markdown("""
Welcome to the **SK Finance Interactive Dashboard** built using **Python, Streamlit, and Plotly**.
This dashboard helps visualize and analyze daily loan disbursals, repayments, profits, and branch performance.
""")

# -----------------------------
# FILE UPLOAD
# -----------------------------
uploaded_file = st.file_uploader("📤 Upload the Finance Excel/CSV file", type=["xlsx", "csv"])
if uploaded_file is not None:
    # Load the data
    if uploaded_file.name.endswith('.csv'):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    # Clean column names
    df.columns = df.columns.str.strip()

    # Ensure Date column is datetime
    df["Date"] = pd.to_datetime(df["Date"])

    # Calculate daily Profit if not present
    if "Profit_or_Loss" not in df.columns:
        df["Profit_or_Loss"] = df["Interest_Earned"] - df["Operating_Expenses"]

    # Sidebar filters
    st.sidebar.header("🔍 Filter Data")
    branch_options = df["Branch_Code"].unique().tolist()
    selected_branches = st.sidebar.multiselect("Select Branch(es):", branch_options, default=branch_options)

    min_date, max_date = df["Date"].min(), df["Date"].max()
    date_range = st.sidebar.date_input("Select Date Range:", [min_date, max_date])

    # Filter data
    filtered_df = df[
        (df["Branch_Code"].isin(selected_branches)) &
        (df["Date"].between(pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])))
    ]

    # -----------------------------
    # KPI SECTION
    # -----------------------------
    st.markdown("### 📈 Key Performance Indicators (KPIs)")
    total_disbursed = filtered_df["Loan_Amount_Disbursed"].sum()
    total_repaid = filtered_df["Loan_Repayment_Received"].sum()
    total_interest = filtered_df["Interest_Earned"].sum()
    total_expense = filtered_df["Operating_Expenses"].sum()
    total_profit = filtered_df["Profit_or_Loss"].sum()

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("💸 Total Loan Disbursed", f"₹{total_disbursed:,.0f}")
    col2.metric("💰 Total Repayments", f"₹{total_repaid:,.0f}")
    col3.metric("🏦 Interest Earned", f"₹{total_interest:,.0f}")
    col4.metric("📉 Operating Expenses", f"₹{total_expense:,.0f}")
    col5.metric("📊 Total Profit / Loss", f"₹{total_profit:,.0f}")

    # -----------------------------
    # VISUAL 1: Profit Trend Over Time
    # -----------------------------
    st.markdown("### 📆 Daily Profit Trend")
    profit_trend = filtered_df.groupby("Date")["Profit_or_Loss"].sum().reset_index()
    fig1 = px.line(profit_trend, x="Date", y="Profit_or_Loss",
                   title="Daily Profit or Loss Over Time",
                   markers=True, line_shape="spline", color_discrete_sequence=["#007BFF"])
    st.plotly_chart(fig1, use_container_width=True)

    # -----------------------------
    # VISUAL 2: Branch-Wise Performance
    # -----------------------------
    st.markdown("### 🏢 Branch-Wise Profit Comparison")
    branch_profit = filtered_df.groupby("Branch_Code")["Profit_or_Loss"].sum().reset_index()
    fig2 = px.bar(branch_profit, x="Branch_Code", y="Profit_or_Loss",
                  text_auto='.2s', title="Branch-Wise Total Profit or Loss",
                  color="Profit_or_Loss", color_continuous_scale="Blues")
    st.plotly_chart(fig2, use_container_width=True)

    # -----------------------------
    # VISUAL 3: Loan Disbursement vs Repayment
    # -----------------------------
    st.markdown("### 💵 Loan Disbursement vs Repayment Comparison")
    disb_repay = filtered_df.groupby("Date")[["Loan_Amount_Disbursed", "Loan_Repayment_Received"]].sum().reset_index()
    fig3 = px.line(disb_repay, x="Date", y=["Loan_Amount_Disbursed", "Loan_Repayment_Received"],
                   title="Daily Loan Disbursement vs Repayment",
                   markers=True)
    st.plotly_chart(fig3, use_container_width=True)

    # -----------------------------
    # VISUAL 4: Top Performing Customers
    # -----------------------------
    st.markdown("### 🧍‍♂️ Top Customers by Profit Contribution")
    if "Customer_ID" in filtered_df.columns:
        customer_profit = filtered_df.groupby("Customer_ID")["Profit_or_Loss"].sum().reset_index().nlargest(10, "Profit_or_Loss")
        fig4 = px.bar(customer_profit, x="Customer_ID", y="Profit_or_Loss",
                      title="Top 10 Customers by Profit", color="Profit_or_Loss",
                      color_continuous_scale="viridis")
        st.plotly_chart(fig4, use_container_width=True)

    # -----------------------------
    # RAW DATA VIEW
    # -----------------------------
    with st.expander("📋 View Filtered Raw Data"):
        st.dataframe(filtered_df, use_container_width=True)

    # -----------------------------
    # DOWNLOAD BUTTON
    # -----------------------------
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button("⬇️ Download Filtered Data as CSV", csv, "filtered_finance_data.csv", "text/csv")

else:
    st.info("👆 Please upload a valid Excel or CSV file to get started.")
