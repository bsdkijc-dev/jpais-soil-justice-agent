"""Module 13 — Decent Rural Youth Soil Justice Employment (15 paid roles) — synthetic pilot evaluation module."""
REQUIRED_15_ROLES = [
    "soil_sample_administration_assistant",
    "soil_information_digitisation_assistant",
    "community_compost_operator",
    "compost_quality_control_assistant",
    "organic_residue_collection_coordinator",
    "regenerative_farming_field_service_assistant",
    "soil_restoration_technician_assistant",
    "mulching_cover_crop_service_worker",
    "erosion_prevention_service_assistant",
    "agroforestry_nursery_worker",
    "sustainable_land_management_assistant",
    "soil_data_administration_technician",
    "cooperative_compost_enterprise_operator",
    "agricultural_sustainability_reporting_assistant",
    "soil_restoration_monitoring_assistant",
]

def verify_paid_youth_jobs(df):
    roles_present = sorted(df["role_name"].unique().tolist())
    return {
        "employment_profiles": int(len(df)),
        "distinct_roles_count": len(roles_present),
        "all_15_roles_covered": set(REQUIRED_15_ROLES).issubset(set(roles_present)),
        "paid_lawful_all": bool(df["is_paid_lawful_role"].all()),
        "unpaid_volunteer_count": int(df["unpaid_volunteer_flag"].sum()),
        "ppe_provided_all": bool(df["ppe_provided_flag"].all()),
        "median_monthly_remuneration_idr": int(df["monthly_remuneration_idr_est"].median()),
    }
