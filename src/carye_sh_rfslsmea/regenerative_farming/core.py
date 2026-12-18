"""Module 8 — Regenerative Farming & Agroecology Justice Intelligence — synthetic pilot evaluation module."""
def evaluate_regenerative_tenure_fit(df):
    return {
        "total_scenarios": int(len(df)),
        "tenant_low_security_count": int((df["tenure_security_fit"] == "LOW_NEEDS_LEASE_PROTECTION").sum()),
        "median_transition_cost_idr_ha": int(df["transition_cost_idr_ha"].median()),
        "high_short_term_yield_dip_risk": int((df["short_term_yield_dip_risk"] == "high").sum()),
    }
