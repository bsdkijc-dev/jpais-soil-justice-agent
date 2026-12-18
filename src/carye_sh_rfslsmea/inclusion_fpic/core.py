"""Module 15 — Inclusive Access, FPIC, Equity & Anti-Exclusion Safeguards — synthetic pilot evaluation module."""
def audit_inclusion_fpic(df, comm_df):
    return {
        "inclusion_scenarios": int(len(df)),
        "benefit_sharing_all": bool(df["benefit_sharing_flag"].all()),
        "adat_communities_count": int(comm_df["adat_community_flag"].sum()),
        "adat_fpic_locked_all": bool((comm_df[comm_df["adat_community_flag"]]["fpic_status"] == "REQUIRED_LOCKED").all()),
    }
