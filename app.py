import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3

# Page configuration
st.set_page_config(
    page_title="Cafe Orders Dashboard",
    page_icon="☕",
    layout="wide"
)

# Load cleaned data
conn = sqlite3.connect("orders.db")
df = pd.read_sql_query("SELECT * FROM orders", conn)
conn.close()

# Title
st.title("☕ Cafe Orders Analysis Dashboard")
st.write("Interactive analysis of cleaned cafe orders data.")

st.divider()

# Sidebar filters
st.sidebar.header("Filters")

branches = st.sidebar.multiselect(
    "Select Branch",
    options=df["branch"].dropna().unique(),
    default=df["branch"].dropna().unique()
)

channels = st.sidebar.multiselect(
    "Select Order Channel",
    options=df["channel"].dropna().unique(),
    default=df["channel"].dropna().unique()
)

filtered = df[
    df["branch"].isin(branches) &
    df["channel"].isin(channels)
]

# Main metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Orders", len(filtered))

col2.metric(
    "Total Sales",
    f"{filtered['price_tl'].sum():.2f} TL"
)

col3.metric(
    "Average Waiting",
    f"{filtered['wait_min'].mean():.1f} min"
)

col4.metric(
    "Total Refunds",
    int(filtered["refunds"].sum())
)

st.divider()

# Charts
left, right = st.columns(2)

with left:
    st.subheader("Sales by Branch")
    sales = filtered.groupby("branch")["price_tl"].sum()

    fig, ax = plt.subplots()
    sales.plot(kind="bar", ax=ax)
    ax.set_ylabel("Sales (TL)")
    ax.set_xlabel("Branch")
    st.pyplot(fig)
    plt.close(fig)

with right:
    st.subheader("Orders by Channel")
    orders = filtered.groupby("channel")["order_id"].count()

    fig, ax = plt.subplots()
    orders.plot(kind="bar", ax=ax)
    ax.set_ylabel("Number of Orders")
    ax.set_xlabel("Channel")
    st.pyplot(fig)
    plt.close(fig)

# Waiting time chart
st.subheader("Average Waiting Time by Branch")

waiting = filtered.groupby("branch")["wait_min"].mean()

fig, ax = plt.subplots()
waiting.plot(kind="bar", ax=ax)
ax.set_ylabel("Minutes")
st.pyplot(fig)
plt.close(fig)

# Data table
st.subheader("Cleaned Orders Data")
st.dataframe(filtered, use_container_width=True)

# Database information
st.divider()
st.subheader("Database")

with sqlite3.connect("orders.db") as connection:
    db_data = pd.read_sql_query(
        "SELECT * FROM orders",
        connection
    )

st.write(f"Records stored in database: {len(db_data)}")