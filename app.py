import streamlit as st
import pandas as pd
import plotly.express as px
import json
from analyze import analyze_dataframe

st.set_page_config(page_title="Data Quality Checker", page_icon="📊", layout="wide")

st.title("📊 Data Quality Report Generator")
st.caption("Upload any CSV file and get an instant quality report with visualizations")

# File upload
uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file:
    # Load the data
    df = pd.read_csv(uploaded_file, encoding="latin1")

    st.success(f"✅ Loaded {len(df)} rows and {len(df.columns)} columns")

    # Show raw data preview
    st.subheader("📋 Data Preview")
    st.dataframe(df.head(10))

    # Run analysis
    report = analyze_dataframe(df)

    # ─────────────────────────────────────
    # SECTION 1 — Summary Metrics
    # ─────────────────────────────────────
    st.subheader("📈 Summary")

    total_nulls = sum(v["null_count"] for v in report["columns"].values())
    total_outliers = sum(v.get("outlier_count", 0) for v in report["columns"].values())
    total_whitespace = sum(v.get("whitespace_issues", 0) for v in report["columns"].values())
    total_negatives = sum(v.get("negative_count", 0) for v in report["columns"].values())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Rows", f"{report['meta']['rows']:,}")
    col2.metric("Missing Values", f"{total_nulls:,}")
    col3.metric("Outliers Found", f"{total_outliers:,}")
    col4.metric("Whitespace Issues", f"{total_whitespace:,}")

    # ─────────────────────────────────────
    # SECTION 2 — Missing Values Chart
    # ─────────────────────────────────────
    st.subheader("🔴 Missing Values by Column")

    null_data = pd.DataFrame({
        "Column": list(report["columns"].keys()),
        "Missing %": [v["null_pct"] for v in report["columns"].values()],
        "Missing Count": [v["null_count"] for v in report["columns"].values()]
    })

    # Only show columns that actually have missing values
    null_data = null_data[null_data["Missing Count"] > 0].sort_values("Missing %", ascending=False)

    if len(null_data) > 0:
        fig1 = px.bar(
            null_data,
            x="Column",
            y="Missing %",
            text="Missing Count",
            color="Missing %",
            color_continuous_scale="Reds",
            title="Which columns have missing data?"
        )
        fig1.update_traces(textposition="outside")
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.success("No missing values found!")

    # ─────────────────────────────────────
    # SECTION 3 — Column Health Scorecard
    # ─────────────────────────────────────
    st.subheader("🟢 Column Health Scorecard")

    health = []
    for col, info in report["columns"].items():
        if info["null_count"] > 0 or info.get("negative_count", 0) > 0:
            status = "Critical"
            score = 1
        elif info.get("outlier_count", 0) > 0 or info.get("whitespace_issues", 0) > 0:
            status = "Warning"
            score = 2
        else:
            status = "Good"
            score = 3
        health.append({"Column": col, "Status": status, "Score": score})

    health_df = pd.DataFrame(health)
    fig2 = px.bar(
        health_df,
        x="Column",
        y="Score",
        color="Status",
        color_discrete_map={
            "Critical": "#ef4444",
            "Warning": "#f59e0b",
            "Good": "#10b981"
        },
        title="Overall health of each column (Green = Good, Orange = Warning, Red = Critical)"
    )
    fig2.update_layout(yaxis=dict(tickvals=[1, 2, 3], ticktext=["Critical", "Warning", "Good"]))
    st.plotly_chart(fig2, use_container_width=True)

    # ─────────────────────────────────────
    # SECTION 4 — Outlier Chart (numeric columns only)
    # ─────────────────────────────────────
    numeric_cols = [col for col, info in report["columns"].items() if info["type"] == "numeric"]

    if numeric_cols:
        st.subheader("🟡 Outlier Analysis")

        selected_col = st.selectbox("Select a column to see outlier distribution:", numeric_cols)

        fig3 = px.box(
            df,
            y=selected_col,
            title=f"Outlier Distribution — {selected_col}",
            color_discrete_sequence=["#6366f1"]
        )
        st.plotly_chart(fig3, use_container_width=True)

        st.caption("The dots outside the box are outliers. The box shows the normal range of data.")

    # ─────────────────────────────────────
    # SECTION 5 — Top Values for Text Columns
    # ─────────────────────────────────────
    text_cols = [col for col, info in report["columns"].items() if info["type"] == "text"]

    if text_cols:
        st.subheader("📊 Top Values in Text Columns")

        selected_text_col = st.selectbox("Select a text column to explore:", text_cols)

        top_values = df[selected_text_col].value_counts().head(10).reset_index()
        top_values.columns = ["Value", "Count"]

        fig4 = px.bar(
            top_values,
            x="Value",
            y="Count",
            title=f"Top 10 most common values in {selected_text_col}",
            color="Count",
            color_continuous_scale="Blues"
        )
        st.plotly_chart(fig4, use_container_width=True)

    # ─────────────────────────────────────
    # SECTION 6 — Issues Summary
    # ─────────────────────────────────────
    st.subheader("⚠️ All Issues Found")

    issues = []
    for col_name, col_info in report["columns"].items():
        if col_info["null_count"] > 0:
            issues.append(f"🔴 **{col_name}** — {col_info['null_count']} missing values ({col_info['null_pct']}%)")
        if col_info.get("negative_count", 0) > 0:
            issues.append(f"🔴 **{col_name}** — {col_info['negative_count']} negative values")
        if col_info.get("outlier_count", 0) > 0:
            issues.append(f"🟡 **{col_name}** — {col_info['outlier_count']} outliers detected")
        if col_info.get("whitespace_issues", 0) > 0:
            issues.append(f"🟡 **{col_name}** — {col_info['whitespace_issues']} whitespace issues")

    if issues:
        for issue in issues:
            st.write(issue)
    else:
        st.success("✅ No issues found! Your data looks clean.")

    # ─────────────────────────────────────
    # SECTION 7 — Column by Column Detail
    # ─────────────────────────────────────
    st.subheader("🔍 Detailed Column Analysis")

    for col_name, col_info in report["columns"].items():
        if col_info["null_count"] > 0 or col_info.get("negative_count", 0) > 0:
            status = "🔴"
        elif col_info.get("outlier_count", 0) > 0 or col_info.get("whitespace_issues", 0) > 0:
            status = "🟡"
        else:
            status = "🟢"

        with st.expander(f"{status} {col_name} ({col_info['type']})"):
            c1, c2 = st.columns(2)
            c1.write(f"**Total values:** {report['meta']['rows']}")
            c1.write(f"**Missing:** {col_info['null_count']} ({col_info['null_pct']}%)")
            c1.write(f"**Unique values:** {col_info['unique_count']}")

            if col_info["type"] == "numeric":
                c2.write(f"**Min:** {col_info['min']}")
                c2.write(f"**Max:** {col_info['max']}")
                c2.write(f"**Mean:** {col_info['mean']}")
                c2.write(f"**Outliers:** {col_info['outlier_count']}")
                c2.write(f"**Negative values:** {col_info['negative_count']}")
            else:
                c2.write(f"**Whitespace issues:** {col_info.get('whitespace_issues', 0)}")
                top = col_info.get("top_values", {})
                for val, count in top.items():
                    c2.write(f"- {val}: {count} times")