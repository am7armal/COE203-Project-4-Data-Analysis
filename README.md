# COE203 – Project 4: Campus Café Orders Data Analysis

## 1. Project Overview

This project builds a complete data analysis pipeline using Python. It processes a messy Campus Café orders dataset, cleans and validates the data, stores the results in an SQLite database, performs statistical analysis, generates visualizations, and presents the results through an interactive Streamlit dashboard.

## 2. Project Objectives

- Identify and handle messy and inconsistent data.
- Clean the dataset step by step using Pandas.
- Store cleaned data in an SQLite database.
- Perform statistical analysis on café orders.
- Generate visualizations using Matplotlib.
- Build an interactive graphical dashboard.
- Automate the complete pipeline.

## 3. Technologies Used

- Python
- Pandas
- SQLite
- Matplotlib
- Streamlit
- PyArrow
- Parquet

## 4. Project Features

### Data Cleaning
- Remove duplicate records.
- Handle missing and invalid values.
- Normalize order channels.
- Parse different date formats.
- Convert waiting times into minutes.
- Validate prices and refund counts.
- Generate a detailed cleaning report.

### Database
Cleaned records are stored in `orders.db`, including the orders and quarantine tables.

### Statistical Analysis
The analysis includes:
- Total number of orders.
- Sales by branch.
- Orders by channel.
- Average waiting time by branch.
- Total refunds.

### Data Visualization
Four charts are generated:
1. Sales by Branch.
2. Orders by Channel.
3. Average Waiting Time.
4. Order Price Distribution.

### Interactive Dashboard
The Streamlit dashboard includes:
- Total orders.
- Total sales.
- Average waiting time.
- Total refunds.
- Branch and channel filters.
- Interactive charts and cleaned data.

### Parquet
The cleaned dataset is saved as `orders_clean.parquet`. A separate script reads selected columns and filters rows based on price.

### Automated Pipeline
The `run_pipeline.py` script runs the cleaning, analysis, and visualization stages, then launches the Streamlit dashboard.

## 5. Project Structure

```text
COE203-Project-4-Data-Analysis/
│
├── contributions/
│   ├── Amjad_harmal_2509115368_am7armal.md
│   ├── AHMED_FARID_ABDELRAHMAN_ABUDAYER_2509115211_xsaox-x.md
│   ├── Ahmed_Al_Fudhaili_2509115320_nn7970795-commits.md
│   └── Ibrahim_Aljifri_2509115325_ibrajif.md
│
├── charts/
│   ├── sales_by_branch.png
│   ├── orders_by_channel.png
│   ├── average_waiting_time.png
│   └── price_distribution.png
│
├── orders_messy.csv
├── clean.py
├── analysis.py
├── visualizations.py
├── parquet_analysis.py
├── run_pipeline.py
├── app.py
├── CLEANING_REPORT.md
├── orders_clean.xlsx
├── orders_clean.parquet
├── orders.db
└── README.md 
```