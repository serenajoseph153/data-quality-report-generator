import pandas as pd
import json
from datetime import datetime

def analyze_dataframe(df):
    report = {
        "meta": {
            "rows": len(df),
            "columns": len(df.columns),
            "analyzed_at": datetime.now().strftime("%Y-%m-%d %H:%M")
        },
        "columns": {}
    }

    for col in df.columns:
        series = df[col]
        col_info = {}

        # Count nulls
        null_count = series.isnull().sum()
        col_info["null_count"] = int(null_count)
        col_info["null_pct"] = round(null_count / len(series) * 100, 2)

        # Count unique values
        col_info["unique_count"] = int(series.nunique())

        # Numeric checks
        if pd.api.types.is_numeric_dtype(series):
            col_info["type"] = "numeric"
            col_info["min"] = float(series.min())
            col_info["max"] = float(series.max())
            col_info["mean"] = round(float(series.mean()), 2)

            # Outlier detection
            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1
            outliers = series[(series < q1 - 1.5*iqr) | (series > q3 + 1.5*iqr)]
            col_info["outlier_count"] = int(len(outliers))

            # Negative values
            col_info["negative_count"] = int((series < 0).sum())

        # Text checks
        else:
            col_info["type"] = "text"

            # Whitespace issues
            whitespace = series.dropna().astype(str).str.strip().ne(
                series.dropna().astype(str)
            ).sum()
            col_info["whitespace_issues"] = int(whitespace)

            # Top values
            col_info["top_values"] = series.value_counts().head(3).to_dict()

        report["columns"][col] = col_info

    return report


# Run it
df = pd.read_csv("sample_data.csv")
report = analyze_dataframe(df)

# Save to JSON
with open("quality_report.json", "w") as f:
    json.dump(report, f, indent=2)

print("Done! Here is your report:")
print(json.dumps(report, indent=2))