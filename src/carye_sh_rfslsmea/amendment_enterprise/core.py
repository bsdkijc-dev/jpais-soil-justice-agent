"""Module 7 — Fair Organic Amendment & Soil Improvement Enterprise Design — synthetic pilot evaluation module."""
def analyze_amendments(df):
    margins = df["unit_price_idr_per_kg"] - df["unit_cost_idr_per_kg"]
    return {
        "product_scenarios": int(len(df)),
        "safety_cleared_count": int(df["safety_clearance_flag"].sum()),
        "positive_margin_count": int((margins > 0).sum()),
        "median_price_idr_kg": int(df["unit_price_idr_per_kg"].median()),
    }
