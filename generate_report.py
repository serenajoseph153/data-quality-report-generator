import json
import requests
import os

def generate_report(analysis_json_path):

    # Load the analysis
    with open(analysis_json_path, "r") as f:
        report = json.load(f)

    # Build the prompt
    prompt = f"""You are a senior data analyst.
    
Here is the data quality analysis of a dataset:
{json.dumps(report, indent=2)}

Write a clear Data Quality Report with these sections:
1. Executive Summary (2-3 sentences on overall health)
2. Critical Issues (problems that MUST be fixed)
3. Column Findings (only columns with real problems)
4. Business Impact (what bad decisions could happen)
5. Recommended Actions (numbered, most urgent first)

Use real numbers from the analysis. Write for a business manager."""

    # Call Claude API
    response = requests.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": os.environ.get("ANTHROPIC_API_KEY"),
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        },
        json={
            "model": "claude-sonnet-4-6",
            "max_tokens": 1000,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }
    )

    result = response.json()
    print(result)
    report_text = result["content"][0]["text"]

    # Save the report
    with open("data_quality_report.md", "w") as f:
        f.write(report_text)

    print(report_text)


generate_report("quality_report.json")