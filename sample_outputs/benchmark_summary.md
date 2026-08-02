# DataSage AI — Benchmark Analytical Q&A Outputs

Executed over `sample_data/ecommerce_sales.csv` (150 rows).

### Question 1: What is the total revenue and profit across all orders?
**Answer**: Comparison across 5 region segments shows **South** leads with **158094.06** in revenue.

- **Verification Status**: `VERIFIED` (Confidence: 100.0%)
- **Intent**: `group_comparison` | **Metrics**: `['revenue', 'profit']` | **Dimensions**: `['region']`
- **Reasoning Summary**: *Heuristic analysis plan created for query: intent 'group_comparison', aggregating '['revenue', 'profit']' over '['region']'.*

**Evidence Table (Top Rows)**:
```json
[
  {
    "region": "South",
    "revenue": 158094.06,
    "profit": 61321.27
  },
  {
    "region": "North",
    "revenue": 144429.55,
    "profit": 54847.61
  },
  {
    "region": "West",
    "revenue": 73726.85,
    "profit": 27636.98
  }
]
```

---

### Question 2: Which region generated the most revenue?
**Answer**: **South** ranked fastest/highest with a total revenue of **158094.06**, followed by **North** (**144429.55**).

- **Verification Status**: `VERIFIED` (Confidence: 100.0%)
- **Intent**: `ranking` | **Metrics**: `['revenue']` | **Dimensions**: `['region']`
- **Reasoning Summary**: *Heuristic analysis plan created for query: intent 'ranking', aggregating '['revenue']' over '['region']'.*

**Evidence Table (Top Rows)**:
```json
[
  {
    "region": "South",
    "revenue": 158094.06
  },
  {
    "region": "North",
    "revenue": 144429.55
  },
  {
    "region": "West",
    "revenue": 73726.85
  }
]
```

---

### Question 3: What were the top 3 products by profit in the Electronics category?
**Answer**: **Electronics** ranked fastest/highest with a total profit of **33505.979999999996**, followed by **Electronics** (**26264.93**).

- **Verification Status**: `VERIFIED` (Confidence: 100.0%)
- **Intent**: `ranking` | **Metrics**: `['profit']` | **Dimensions**: `['category', 'product']`
- **Reasoning Summary**: *Heuristic analysis plan created for query: intent 'ranking', aggregating '['profit']' over '['category', 'product']'.*

**Evidence Table (Top Rows)**:
```json
[
  {
    "category": "Electronics",
    "product": "Wireless Earbuds",
    "profit": 33505.979999999996
  },
  {
    "category": "Electronics",
    "product": "4K Monitor 27in",
    "profit": 26264.93
  },
  {
    "category": "Electronics",
    "product": "Pro Laptop 15",
    "profit": 23768.26
  }
]
```

---

### Question 4: Compare revenue across customer segments.
**Answer**: Comparison across 5 region segments shows **South** leads with **158094.06** in revenue.

- **Verification Status**: `VERIFIED` (Confidence: 100.0%)
- **Intent**: `group_comparison` | **Metrics**: `['revenue']` | **Dimensions**: `['region']`
- **Reasoning Summary**: *Heuristic analysis plan created for query: intent 'group_comparison', aggregating '['revenue']' over '['region']'.*

**Evidence Table (Top Rows)**:
```json
[
  {
    "region": "South",
    "revenue": 158094.06
  },
  {
    "region": "North",
    "revenue": 144429.55
  },
  {
    "region": "West",
    "revenue": 73726.85
  }
]
```

---

### Question 5: What percentage of total revenue comes from Electronics?
**Answer**: **South** accounts for the largest share at **32.07%** of total revenue.

- **Verification Status**: `VERIFIED` (Confidence: 100.0%)
- **Intent**: `percentage_share` | **Metrics**: `['revenue']` | **Dimensions**: `['region']`
- **Reasoning Summary**: *Heuristic analysis plan created for query: intent 'percentage_share', aggregating '['revenue']' over '['region']'.*

**Evidence Table (Top Rows)**:
```json
[
  {
    "region": "South",
    "revenue": 158094.06,
    "revenue_share_pct": 32.07
  },
  {
    "region": "North",
    "revenue": 144429.55,
    "revenue_share_pct": 29.3
  },
  {
    "region": "West",
    "revenue": 73726.85,
    "revenue_share_pct": 14.96
  }
]
```

---

### Question 6: Show the trend in monthly revenue over time.
**Answer**: Calculated analytical query over 150 rows:
- **2026-01**: 100908.94
- **2026-05**: 95769.56999999999
- **2026-03**: 90878.79000000001

- **Verification Status**: `VERIFIED` (Confidence: 100.0%)
- **Intent**: `time_trend` | **Metrics**: `['revenue']` | **Dimensions**: `['period']`
- **Reasoning Summary**: *Heuristic analysis plan created for query: intent 'time_trend', aggregating '['revenue']' over '['date']'.*

**Evidence Table (Top Rows)**:
```json
[
  {
    "period": "2026-01",
    "revenue": 100908.94
  },
  {
    "period": "2026-05",
    "revenue": 95769.56999999999
  },
  {
    "period": "2026-03",
    "revenue": 90878.79000000001
  }
]
```

---

### Question 7: Which month grew fastest in revenue?
**Answer**: **2026-05** recorded the fastest growth with a **80.87%** change in revenue.

- **Verification Status**: `VERIFIED` (Confidence: 100.0%)
- **Intent**: `growth_rate` | **Metrics**: `['revenue']` | **Dimensions**: `['period']`
- **Reasoning Summary**: *Heuristic analysis plan created for query: intent 'growth_rate', aggregating '['revenue']' over '['date']'.*

**Evidence Table (Top Rows)**:
```json
[
  {
    "period": "2026-01",
    "revenue": 100908.94,
    "revenue_change": null,
    "revenue_growth_pct": null
  },
  {
    "period": "2026-05",
    "revenue": 95769.56999999999,
    "revenue_change": 42821.04999999999,
    "revenue_growth_pct": 80.87
  },
  {
    "period": "2026-03",
    "revenue": 90878.79000000001,
    "revenue_change": 12939.560000000012,
    "revenue_growth_pct": 16.6
  }
]
```

---

### Question 8: What is the distribution of unit prices?
**Answer**: Calculated analytical query over 150 rows:
- **South**: 158094.06
- **North**: 144429.55
- **West**: 73726.85

- **Verification Status**: `VERIFIED` (Confidence: 100.0%)
- **Intent**: `distribution` | **Metrics**: `['revenue']` | **Dimensions**: `['region']`
- **Reasoning Summary**: *Heuristic analysis plan created for query: intent 'distribution', aggregating '['revenue']' over '['region']'.*

**Evidence Table (Top Rows)**:
```json
[
  {
    "region": "South",
    "revenue": 158094.06
  },
  {
    "region": "North",
    "revenue": 144429.55
  },
  {
    "region": "West",
    "revenue": 73726.85
  }
]
```

---

### Question 9: Are there any unusual or outlier transactions in revenue?
**Answer**: Calculated analytical query over 150 rows:
- **Central**: 17514.25
- **West**: 14645.96
- **South**: 13586.76

- **Verification Status**: `VERIFIED` (Confidence: 100.0%)
- **Intent**: `outlier_detection` | **Metrics**: `['revenue']` | **Dimensions**: `['region']`
- **Reasoning Summary**: *Heuristic analysis plan created for query: intent 'outlier_detection', aggregating '['revenue']' over '['region']'.*

**Evidence Table (Top Rows)**:
```json
[
  {
    "order_id": "ORD-1083",
    "date": "2026-05-26 00:00:00",
    "region": "Central",
    "category": "Electronics",
    "product": "Pro Laptop 15",
    "units": 17,
    "unit_price": 1030.25,
    "revenue": 17514.25,
    "cost": 11384.26,
    "profit": 6129.99,
    "customer_segment": "Corporate",
    "period": "2026-05-26"
  },
  {
    "order_id": "ORD-1132",
    "date": "2026-03-31 00:00:00",
    "region": "West",
    "category": "Electronics",
    "product": "Pro Laptop 15",
    "units": 19,
    "unit_price": 770.84,
    "revenue": 14645.96,
    "cost": 9519.87,
    "profit": 5126.09,
    "customer_segment": "Consumer",
    "period": "2026-03-31"
  },
  {
    "order_id": "ORD-1029",
    "date": "2026-06-10 00:00:00",
    "region": "South",
    "category": "Furniture",
    "product": "Executive Desk",
    "units": 18,
    "unit_price": 754.82,
    "revenue": 13586.76,
    "cost": 8152.06,
    "profit": 5434.7,
    "customer_segment": "Consumer",
    "period": "2026-06-10"
  }
]
```

---

### Question 10: Which region generated the highest average profit for Corporate customers?
**Answer**: **South** ranked fastest/highest with a total profit of **1533.0317499999999**, followed by **West** (**1454.5778947368422**).

- **Verification Status**: `VERIFIED` (Confidence: 100.0%)
- **Intent**: `ranking` | **Metrics**: `['profit']` | **Dimensions**: `['region']`
- **Reasoning Summary**: *Heuristic analysis plan created for query: intent 'ranking', aggregating '['profit']' over '['region']'.*

**Evidence Table (Top Rows)**:
```json
[
  {
    "region": "South",
    "profit": 1533.0317499999999
  },
  {
    "region": "West",
    "profit": 1454.5778947368422
  },
  {
    "region": "Central",
    "profit": 1163.6055555555556
  }
]
```

---

