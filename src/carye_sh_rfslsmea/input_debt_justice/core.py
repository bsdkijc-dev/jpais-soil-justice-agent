"""Module 17 — Input Dependency, Debt Risk & Household Cost Justice — synthetic pilot evaluation module."""
def analyze_input_debt(df):
    return {
        "total_scenarios": int(len(df)),
        "high_debt_risk_count": int((df["debt_risk_band"] == "high").sum()),
        "mean_input_delta_pct": round(float(df["estimated_input_delta_pct"].mean()), 2),
        "no_guaranteed_savings_all": bool(df["no_guaranteed_savings_flag"].all()),
    }
