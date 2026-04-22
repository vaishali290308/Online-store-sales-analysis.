# ===============================
# ONLINE SALES ANALYSIS WEBSITE
# ===============================

from flask import Flask, render_template
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

app = Flask(__name__)

# -------------------------------
# LOAD & CLEAN DATA
# -------------------------------
def load_data():
    try:
        raw = pd.read_excel("sales.xlsx", header=None)

        header_row = None
        for i in range(len(raw)):
            if raw.iloc[i].astype(str).str.contains("Order No").any():
                header_row = i
                break

        df = pd.read_excel("sales.xlsx", header=header_row)

        df.columns = df.columns.str.strip()
        df = df.loc[:, ~df.columns.str.contains('^Unnamed')]

        # Rename columns
        df.rename(columns={
            "Retail Price (USD)": "Price",
            "Order Quantity": "Quantity",
            "Total (USD)": "Total"
        }, inplace=True)

        # Convert types
        df["Quantity"] = pd.to_numeric(df["Quantity"], errors='coerce')
        df["Price"] = pd.to_numeric(df["Price"], errors='coerce')
        df["Total"] = pd.to_numeric(df["Total"], errors='coerce')

        # Drop NaNs
        df.dropna(inplace=True)

        return df

    except FileNotFoundError:
        return None

# -------------------------------
# ANALYSIS FUNCTIONS
# -------------------------------
def get_insights(df):
    total_sales = df["Total"].sum()
    avg_order = df["Total"].mean()
    top_product = df.groupby("Product") ["Total"].sum().idxmax() if "Product" in df.columns else "N/A"

    return {
        "total_sales": round(total_sales, 2),
        "avg_order": round(avg_order, 2),
        "top_product": top_product
    }


def top_customers_chart(df):
    top_customers = df.groupby("Customer Name")["Total"].sum().sort_values(ascending=False).head(5)

    plt.figure()
    top_customers.plot(kind="bar")
    plt.title("Top 5 Customers")
    plt.xlabel("Customer")
    plt.ylabel("Sales")

    if not os.path.exists("static"):
        os.makedirs("static")

    plt.savefig("static/top_customers.png")
    plt.close()


# -------------------------------
# ROUTE
# -------------------------------
@app.route('/')
def home():
    df = load_data()

    if df is None:
        return "Error: sales.xlsx file not found"

    insights = get_insights(df)
    top_customers_chart(df)

    return render_template("index.html", insights=insights)


# -------------------------------
# RUN APP
# -------------------------------
if __name__ == '__main__':
    app.run(debug=True)


# ===============================
# HTML TEMPLATE (save as templates/index.html)
# ===============================

"""
<!DOCTYPE html>
<html>
<head>
    <title>Sales Dashboard</title>
</head>
<body>
    <h1>Online Sales Analysis</h1>

    <h2>Insights</h2>
    <p>Total Sales: {{ insights.total_sales }}</p>
    <p>Average Order Value: {{ insights.avg_order }}</p>
    <p>Top Product: {{ insights.top_product }}</p>

    <h2>Top Customers</h2>
    <img src="/static/top_customers.png" width="500">

</body>
</html>
"""

# ===============================
# HOW TO RUN
# ===============================
# 1. Put sales.xlsx in same folder
# 2. Create folder: templates -> add index.html
# 3. Run: python app.py
# 4. Open: http://127.0.0.1:5000
