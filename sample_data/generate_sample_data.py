import os
import pandas as pd
import numpy as np

# Ensure directory exists
os.makedirs("sample_data", exist_ok=True)

np.random.seed(42)

regions = ["North", "South", "East", "West", "Central"]
categories = ["Electronics", "Furniture", "Office Supplies", "Apparel"]
products_by_cat = {
    "Electronics": ["Pro Laptop 15", "Wireless Earbuds", "4K Monitor 27in", "Smart Watch Ultra"],
    "Furniture": ["Ergonomic Desk Chair", "Standing Desk Motorized", "Bookshelf 5-Tier", "Executive Desk"],
    "Office Supplies": ["Gel Pens 12-Pack", "Heavy Duty Stapler", "A4 Copy Paper Box", "Whiteboard 4x3ft"],
    "Apparel": ["Performance Fleece", "Cotton Polo Shirt", "All-Weather Jacket", "Running Shoes"]
}
segments = ["Consumer", "Corporate", "Small Business"]

start_date = pd.to_datetime("2026-01-01")
end_date = pd.to_datetime("2026-06-30")
dates = pd.date_range(start_date, end_date, freq="D")

records = []
order_id = 1001

for i in range(150):
    date = np.random.choice(dates)
    region = np.random.choice(regions, p=[0.30, 0.20, 0.25, 0.15, 0.10]) # North grows fastest
    category = np.random.choice(categories, p=[0.40, 0.25, 0.20, 0.15])
    product = np.random.choice(products_by_cat[category])
    segment = np.random.choice(segments, p=[0.50, 0.35, 0.15])
    
    units = int(np.random.randint(1, 20))
    if category == "Electronics":
        unit_price = round(float(np.random.uniform(150.0, 1200.0)), 2)
        cost_ratio = 0.65
    elif category == "Furniture":
        unit_price = round(float(np.random.uniform(200.0, 800.0)), 2)
        cost_ratio = 0.60
    elif category == "Office Supplies":
        unit_price = round(float(np.random.uniform(15.0, 80.0)), 2)
        cost_ratio = 0.40
    else:
        unit_price = round(float(np.random.uniform(40.0, 180.0)), 2)
        cost_ratio = 0.45
        
    revenue = round(units * unit_price, 2)
    cost = round(revenue * cost_ratio, 2)
    profit = round(revenue - cost, 2)
    
    records.append({
        "order_id": f"ORD-{order_id}",
        "date": str(pd.to_datetime(date).strftime("%Y-%m-%d")),
        "region": region,
        "category": category,
        "product": product,
        "units": units,
        "unit_price": unit_price,
        "revenue": revenue,
        "cost": cost,
        "profit": profit,
        "customer_segment": segment
    })
    order_id += 1

df = pd.DataFrame(records)
# Sort by date
df = df.sort_values(by="date").reset_index(drop=True)

df.to_csv("sample_data/ecommerce_sales.csv", index=False)
df.to_excel("sample_data/ecommerce_sales.xlsx", index=False, engine="openpyxl")

print("Generated sample_data/ecommerce_sales.csv and ecommerce_sales.xlsx with 150 rows.")
