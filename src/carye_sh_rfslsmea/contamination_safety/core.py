"""Module 18 — Contamination, Liability, Occupational Safety & Grievance Channels — synthetic pilot evaluation module."""
def audit_contamination_safety(df):
    ind = df[df["hazard_category"] == "unknown_industrial_waste"]
    return {
        "total_scenarios": int(len(df)),
        "critical_stop_work_count": int((df["severity_level"] == "CRITICAL_STOP_WORK").sum()),
        "unknown_industrial_all_excluded": bool(ind["material_excluded_flag"].all()) if len(ind) else True,
        "non_retaliation_all": bool(df["non_retaliation_safeguard_flag"].all()),
    }
