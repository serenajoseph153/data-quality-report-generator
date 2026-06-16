# Data Quality Report Generator

A Python tool that automatically analyzes any CSV file 
and generates a data quality report.

## What It Does
- Detects missing values in every column
- Finds outliers using IQR method
- Catches whitespace issues in text columns
- Finds negative values where unexpected

## Tech Stack
- Python
- Pandas
- Streamlit

## How to Run
1. Install requirements:
pip install pandas streamlit

2. Run the app:
python -m streamlit run app.py

3. Upload any CSV file and get instant quality report