"""Module 5 — Organic Biomass Commons & Residue Resource Mapping — synthetic pilot evaluation module."""
def assess_biomass_commons(df):
    return {
        "total_scenarios": int(len(df)),
        "dispossession_risk_count": int(df["dispossession_risk_flag"].sum()),
        "rejected_contaminated_count": int((df["contamination_screening_status"] == "REJECTED_CONTAMINATED").sum()),
        "clean_screened_count": int((df["contamination_screening_status"] == "CLEAN_SCREENED").sum()),
    }
