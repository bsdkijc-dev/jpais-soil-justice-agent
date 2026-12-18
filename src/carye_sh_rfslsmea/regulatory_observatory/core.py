"""Module 1 — Soil Justice, Land Rights & Regulatory Observatory — synthetic pilot evaluation module."""
def audit_instruments(df):
    verified = df[df["verification_status"] == "VERIFIED_PHASE_1_JDIH"]
    synthetic = df[df["synthetic_flag"] == True]
    revoked_70_2011_flagged = bool((verified["effective_status"] == "IN_FORCE_REVOKES_70_2011").any())
    return {
        "total_instruments": int(len(df)),
        "verified_jdih_anchors": int(len(verified)),
        "synthetic_placeholder_slots": int(len(synthetic)),
        "permentan_01_2019_revokes_70_2011_tracked": revoked_70_2011_flagged,
    }
