"""Module 3 — Equitable Soil Testing Access & Independent Soil Information — synthetic pilot evaluation module."""
def evaluate_testing_access(df):
    return {
        "scenario_count": int(len(df)),
        "vendor_conflict_free_pct": round(float(df["vendor_conflict_free_flag"].mean() * 100), 1),
        "farmer_data_ownership_pct": round(float(df["farmer_data_ownership_flag"].mean() * 100), 1),
        "median_cost_idr": int(df["estimated_cost_idr_per_sample"].median()),
        "barrier_high_cost_count": int((df["affordability_band"] == "barrier_high_cost").sum()),
    }
