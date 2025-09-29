
# For Matplotlib plots
import matplotlib
matplotlib.use('Agg')   # Non-GUI backend
import matplotlib.pyplot as plt
import io
import base64

# For Plotly interactive plots
import plotly.express as px
import plotly.io as pio

# Other imports
import pandas as pd
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Load data
df = pd.read_csv("sales.csv")
df["Total"] = df["Quantity"] * df["Price"]
df["Date"] = pd.to_datetime(df["Date"])
df["Weekday"] = df["Date"].dt.day_name()




@app.route("/second_page")
def second_page():
    # initial legend = 'Category'
    legend_type = request.args.get("legend", "Category")
    img = generate_matplotlib_plot(legend_type)
    return render_template("second_page.html", plot_img=img, legend_type=legend_type)

@app.route("/update_plot", methods=["GET"])
def update_plot():
    legend_type = request.args.get("legend", "Category")
    img = generate_matplotlib_plot(legend_type)
    return jsonify({"img": img})

# Function to generate matplotlib plot as base64
def generate_matplotlib_plot(legend_type="Category"):
    plt.figure(figsize=(8,4))
    if legend_type == "Category":
        grouped = df.groupby("Category")["Total"].sum()
    else:  # legend_type == "Product"
        grouped = df.groupby("Product")["Total"].sum()
    
    grouped.plot(kind="bar", color='skyblue')
    plt.title(f"Total Sales by {legend_type}")
    plt.ylabel("Total Sales")
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    img_base64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    buf.close()
    plt.close()
    return img_base64

@app.route("/")
def dashboard():
    charts = {}

    # 1. Sales over time
    sales_time = df.groupby("Date")["Total"].sum().reset_index()
    fig1 = px.line(sales_time, x="Date", y="Total", title="Sales Over Time")
    charts["time"] = pio.to_html(fig1, full_html=False)

    # 2. Sales by category
    sales_cat = df.groupby("Category")["Total"].sum().reset_index()
    fig2 = px.bar(sales_cat, x="Category", y="Total", title="Sales by Category", color="Category")
    charts["category"] = pio.to_html(fig2, full_html=False)

    # 3. Top 5 products
    top_products = df.groupby("Product")["Total"].sum().reset_index().sort_values("Total", ascending=False).head(5)
    fig3 = px.bar(top_products, x="Product", y="Total", title="Top 5 Products", color="Product")
    charts["top_products"] = pio.to_html(fig3, full_html=False)

    # 4. Quantity vs Price (bubble)
    fig4 = px.scatter(df, x="Quantity", y="Price", size="Total", color="Category",
                      title="Quantity vs Price (Bubble size = Sales)", hover_data=["Product"])
    charts["scatter"] = pio.to_html(fig4, full_html=False)

    # 5. Sales by Day of Week
    weekday_sales = df.groupby("Weekday")["Total"].sum().reindex(
        ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    ).reset_index()
    fig5 = px.bar(weekday_sales, x="Weekday", y="Total", title="Sales by Day of Week", color="Weekday")
    charts["weekday"] = pio.to_html(fig5, full_html=False)

    # 6. Category Trend Over Time
    category_trend = df.groupby(["Date","Category"])["Total"].sum().reset_index()
    fig6 = px.line(category_trend, x="Date", y="Total", color="Category", title="Category Sales Trend Over Time")
    charts["cat_trend"] = pio.to_html(fig6, full_html=False)

    # 7. Heatmap (Category vs Product)
    pivot = df.pivot_table(index="Category", columns="Product", values="Total", aggfunc="sum", fill_value=0)
    fig7 = px.imshow(pivot, text_auto=True, aspect="auto", title="Sales Heatmap (Category vs Product)")
    charts["heatmap"] = pio.to_html(fig7, full_html=False)

    # 8. Category Share (Donut Chart)
    fig8 = px.pie(sales_cat, values="Total", names="Category", hole=0.4, title="Category Sales Share")
    charts["donut"] = pio.to_html(fig8, full_html=False)

    return render_template("dashboard.html", charts=charts)

if __name__ == "__main__":
    app.run(debug=True)
