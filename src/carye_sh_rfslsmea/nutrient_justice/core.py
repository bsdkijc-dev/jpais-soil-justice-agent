"""Module 4 — Unbiased Soil Fertility & Nutrient Justice Intelligence — synthetic pilot evaluation module."""
def screen_nutrient_recommendations(df):
    blocked = df[~df["soil_test_verified_flag"]]
    return {
        "total_scenarios": int(len(df)),
        "blocked_missing_soil_context": int(len(blocked)),
        "high_vendor_bias_risk": int((df["vendor_bias_risk"] == "high_commercial_push").sum()),
        "mean_synthetic_input_change_pct": round(float(df["synthetic_input_change_pct_est"].mean()), 2),
    }
