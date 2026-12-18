"""Module 19 — Public Soil Investment, Subsidy Equity & Accountability Analysis — synthetic pilot evaluation module."""
def evaluate_public_investment(df):
    return {
        "total_scenarios": int(len(df)),
        "mean_equity_score": round(float(df["distributional_equity_score_0_1"].mean()), 3),
        "mean_additionality_score": round(float(df["additionality_score_0_1"].mean()), 3),
        "high_capture_risk_count": int((df["capture_fraud_risk_band"] == "high").sum()),
        "maintenance_secured_count": int(df["maintenance_funding_secured_flag"].sum()),
    }
