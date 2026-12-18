"""Phase 2 builder for CARYE-SH-SJ-RFSLSMEA v1.0 (Micro-Agent 63).

Generates:
- Repository directory scaffold and root governance/metadata files
- 29 normalized synthetic datasets (fixed seed 20261218) as CSV & Parquet
- 29 JSON Schema definitions + portable Knowledge Graph schema JSON
- DuckDB & SQLite databases populated with all 29 tables
- SHA-256 provenance manifest & governance registers
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import random
import sqlite3
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

SEED = 20261218
CREATED_AT = "2026-12-18T12:51:00+07:00"
SCHEMA_VERSION = "1.0.0"
DATA_ORIGIN = f"SYNTHETIC_PILOT_SEED_{SEED}"
PROVENANCE_STATUS = "SYNTHETIC_ONLY_NO_FIELD_EVIDENCE"

BASE_DIR = Path(__file__).resolve().parents[2]


def base_cols(prefix: str, idx: int) -> dict[str, Any]:
    return {
        "record_id": f"{prefix}-{idx:05d}",
        "data_origin": DATA_ORIGIN,
        "synthetic_flag": True,
        "created_at": CREATED_AT,
        "schema_version": SCHEMA_VERSION,
        "provenance_status": PROVENANCE_STATUS,
    }


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_dirs() -> None:
    dirs = [
        "docs",
        "data/synthetic/csv",
        "data/synthetic/parquet",
        "data/reference",
        "data/schemas",
        "data/manifests",
        "notebooks",
        "src/carye_sh_rfslsmea",
        "tests",
        "reports/audit",
        "reports/soil",
        "reports/technical",
        "reports/enterprise",
        "reports/policy",
        "reports/evaluation",
        "governance",
    ]
    for d in dirs:
        (BASE_DIR / d).mkdir(parents=True, exist_ok=True)


def generate_datasets(rng: random.Random) -> dict[str, pd.DataFrame]:
    datasets: dict[str, pd.DataFrame] = {}

    regions = [
        ("Jawa Barat", "Highland Vegetable & Rice"),
        ("Jawa Tengah", "Lowland Irrigated Rice"),
        ("Jawa Timur", "Dryland Maize & Cassava"),
        ("DI Yogyakarta", "Peri-Urban Horticulture"),
        ("Sumatera Utara", "Upland Agroforestry"),
        ("Sumatera Barat", "Slope Terrace Paddy"),
        ("Lampung", "Mixed Perennial & Maize"),
        ("Sulawesi Selatan", "Cocoa & Rice Valley"),
        ("Bali", "Subak Irrigated Terrace"),
        ("Nusa Tenggara Barat", "Semi-Arid Dryland"),
        ("Kalimantan Selatan", "Swampland & Mineral Edge"),
        ("Papua Barat Daya", "Customary Forest Margin"),
    ]
    fpic_options = ["NOT_APPLICABLE_SYNTHETIC", "REQUIRED_LOCKED", "PENDING_CONSULTATION_LOCKED"]
    tenure_types = ["SMALLHOLDER_OWNED", "TENANT_SHARECROPPER", "ADAT_COMMUNAL", "VILLAGE_COMMONS", "LEASEHOLD"]
    soil_orders = ["Inceptisol", "Ultisol", "Andisol", "Entisol", "Vertisol", "Oxisol", "Alfisol"]
    textures = ["sandy_loam", "silt_loam", "clay_loam", "loam", "silty_clay", "clay"]
    crops = ["rice", "maize", "cassava", "chili", "shallot", "soybean", "cocoa", "coffee", "mixed_vegetables"]

    # 1. rural_communities (12)
    rows = []
    for i in range(1, 13):
        prov, agro = regions[i - 1]
        r = base_cols("COM", i)
        r.update({
            "community_id": r["record_id"],
            "community_name": f"Desa Sintetis {i:02d} ({prov})",
            "province_label": prov,
            "agro_ecological_zone": agro,
            "adat_community_flag": i in (5, 6, 9, 12),
            "dominant_tenure_type": rng.choice(tenure_types),
            "fpic_status": "REQUIRED_LOCKED" if i in (5, 6, 9, 12) else "PENDING_CONSULTATION_LOCKED",
            "benefit_sharing_flag": True,
            "grievance_channel_id": f"GRV-COM-{i:03d}",
        })
        rows.append(r)
    datasets["rural_communities"] = pd.DataFrame(rows)
    com_ids = [r["community_id"] for r in rows]

    # 2. aggregate_producer_segments (600)
    rows = []
    for i in range(1, 601):
        r = base_cols("PRD", i)
        cid = rng.choice(com_ids)
        r.update({
            "producer_segment_id": r["record_id"],
            "community_id": cid,
            "tenure_type": rng.choice(tenure_types),
            "gender_group": rng.choice(["women_producers", "men_producers", "mixed_household"]),
            "disability_inclusion_group": rng.random() < 0.08,
            "land_area_ha_band": rng.choice(["<0.25", "0.25-0.5", "0.5-1.0", "1.0-2.0"]),
            "primary_crop": rng.choice(crops),
            "household_count_est": rng.randint(5, 45),
            "debt_vulnerability_band": rng.choice(["low", "moderate", "high"]),
            "fpic_status": "PENDING_CONSULTATION_LOCKED",
            "grievance_channel_id": f"GRV-COM-{com_ids.index(cid)+1:03d}",
        })
        rows.append(r)
    datasets["aggregate_producer_segments"] = pd.DataFrame(rows)

    # 3. aggregate_youth_segments (600)
    rows = []
    for i in range(1, 601):
        r = base_cols("YTH", i)
        cid = rng.choice(com_ids)
        r.update({
            "youth_segment_id": r["record_id"],
            "community_id": cid,
            "age_band": rng.choice(["18-22", "23-27", "28-30"]),
            "gender_group": rng.choice(["young_women", "young_men", "mixed_youth"]),
            "disability_access_needed": rng.random() < 0.07,
            "education_band": rng.choice(["secondary", "vocational_agri", "tertiary_non_agri", "primary_plus_rpl"]),
            "current_work_status": rng.choice(["precarious_casual", "unpaid_family", "underemployed", "seasonal_farm"]),
            "segment_size_est": rng.randint(4, 30),
            "grievance_channel_id": f"GRV-COM-{com_ids.index(cid)+1:03d}",
        })
        rows.append(r)
    datasets["aggregate_youth_segments"] = pd.DataFrame(rows)

    # 4. agricultural_soil_categories (120)
    rows = []
    for i in range(1, 121):
        r = base_cols("SOCAT", i)
        r.update({
            "soil_category_id": r["record_id"],
            "soil_order": rng.choice(soil_orders),
            "texture_class": rng.choice(textures),
            "drainage_class": rng.choice(["poor", "moderate", "well_drained", "excessive"]),
            "slope_class_pct": rng.choice(["0-3", "3-8", "8-15", "15-30", ">30"]),
            "typical_ph_band": rng.choice(["4.5-5.5_acidic", "5.5-6.5_slightly_acidic", "6.5-7.5_neutral", "7.5-8.2_alkaline"]),
            "interpretation_scope": "SYNTHETIC_CONTEXT_SPECIFIC_NO_UNIVERSAL_THRESHOLD",
        })
        rows.append(r)
    datasets["agricultural_soil_categories"] = pd.DataFrame(rows)
    soil_cat_ids = [r["soil_category_id"] for r in rows]

    # 5. soil_health_profiles (300)
    rows = []
    for i in range(1, 301):
        r = base_cols("SHP", i)
        cid = rng.choice(com_ids)
        soc = round(rng.uniform(0.45, 3.80), 2)
        som = round(soc * 1.724, 2)
        r.update({
            "soil_profile_id": r["record_id"],
            "community_id": cid,
            "soil_category_id": rng.choice(soil_cat_ids),
            "measurement_tier": rng.choice(["FIELD_PROXY", "ACCREDITED_LAB_SIMULATED"]),
            "ph_value": round(rng.uniform(4.4, 7.9), 2),
            "soc_pct": soc,
            "som_pct": som,
            "bulk_density_g_cm3": round(rng.uniform(1.02, 1.58), 2),
            "infiltration_mm_hr": round(rng.uniform(3.0, 48.0), 1),
            "cec_cmol_kg": round(rng.uniform(5.0, 32.0), 1),
            "ec_salinity_ds_m": round(rng.uniform(0.1, 2.8), 2),
            "earthworm_count_per_m2": rng.randint(0, 65),
            "data_ownership_holder": "FARMER_OR_COOPERATIVE_CONSENT_REQUIRED",
            "consent_status": "SYNTHETIC_CONSENT_PLACEHOLDER",
        })
        rows.append(r)
    datasets["soil_health_profiles"] = pd.DataFrame(rows)
    shp_ids = [r["soil_profile_id"] for r in rows]

    # 6. soil_degradation_scenarios (250)
    rows = []
    for i in range(1, 251):
        r = base_cols("DEG", i)
        r.update({
            "degradation_scenario_id": r["record_id"],
            "soil_profile_id": rng.choice(shp_ids),
            "degradation_driver": rng.choice(["som_depletion", "sheet_erosion", "compaction", "acidification", "salinization", "nutrient_mining"]),
            "severity_band": rng.choice(["low", "moderate", "high", "severe"]),
            "estimated_topsoil_loss_t_ha_yr": round(rng.uniform(1.5, 42.0), 1),
            "tenure_pressure_flag": rng.random() < 0.55,
            "remediation_priority": rng.choice(["urgent", "medium", "preventive"]),
        })
        rows.append(r)
    datasets["soil_degradation_scenarios"] = pd.DataFrame(rows)

    # 7. soil_testing_access_scenarios (200)
    rows = []
    for i in range(1, 201):
        r = base_cols("TST", i)
        r.update({
            "testing_scenario_id": r["record_id"],
            "community_id": rng.choice(com_ids),
            "pathway_tier": rng.choice(["community_sample_admin", "basic_field_screening", "accredited_lab_analysis", "independent_advisory"]),
            "estimated_cost_idr_per_sample": rng.choice([25000, 65000, 150000, 275000, 420000]),
            "vendor_conflict_free_flag": rng.random() < 0.85,
            "farmer_data_ownership_flag": True,
            "turnaround_days": rng.randint(2, 21),
            "affordability_band": rng.choice(["affordable_shared", "subsidy_assisted", "barrier_high_cost"]),
        })
        rows.append(r)
    datasets["soil_testing_access_scenarios"] = pd.DataFrame(rows)

    # 8. nutrient_management_scenarios (250)
    rows = []
    for i in range(1, 251):
        r = base_cols("NUT", i)
        verified = rng.random() < 0.72
        r.update({
            "nutrient_scenario_id": r["record_id"],
            "soil_profile_id": rng.choice(shp_ids),
            "crop_name": rng.choice(crops),
            "soil_test_verified_flag": verified,
            "primary_constraint": rng.choice(["low_n", "low_p_fixation", "low_k", "low_ph_lime_needed", "low_som", "micronutrient_zn_b"]),
            "recommendation_status": "CONTEXT_DEPENDENT_REVIEW_REQUIRED" if verified else "BLOCKED_MISSING_SOIL_CONTEXT",
            "vendor_bias_risk": rng.choice(["low_independent", "moderate", "high_commercial_push"]),
            "synthetic_input_change_pct_est": round(rng.uniform(-35.0, 10.0), 1),
        })
        rows.append(r)
    datasets["nutrient_management_scenarios"] = pd.DataFrame(rows)

    # 9. organic_biomass_resource_scenarios (250)
    rows = []
    for i in range(1, 251):
        r = base_cols("BIO", i)
        competing = rng.choice(["livestock_feed", "cooking_fuel", "direct_mulch", "none_surplus", "competing_high_risk"])
        r.update({
            "biomass_scenario_id": r["record_id"],
            "community_id": rng.choice(com_ids),
            "feedstock_type": rng.choice(["rice_straw", "rice_husk", "maize_stover", "market_organics", "cattle_manure", "poultry_litter", "pruning_green_waste"]),
            "moisture_pct": round(rng.uniform(12.0, 78.0), 1),
            "cn_ratio_est": round(rng.uniform(12.0, 85.0), 1),
            "seasonal_volume_t_quarter": round(rng.uniform(0.5, 45.0), 2),
            "competing_community_use": competing,
            "contamination_screening_status": rng.choice(["CLEAN_SCREENED", "PENDING_SCREENING", "REJECTED_CONTAMINATED"]),
            "dispossession_risk_flag": competing in ("livestock_feed", "cooking_fuel", "competing_high_risk"),
        })
        rows.append(r)
    datasets["organic_biomass_resource_scenarios"] = pd.DataFrame(rows)
    bio_ids = [r["biomass_scenario_id"] for r in rows]

    # 10. compost_production_scenarios (250)
    rows = []
    for i in range(1, 251):
        r = base_cols("CMP", i)
        r.update({
            "compost_prod_id": r["record_id"],
            "biomass_scenario_id": rng.choice(bio_ids),
            "operation_scale": rng.choice(["household", "community_unit", "cooperative_enterprise"]),
            "initial_cn_ratio": round(rng.uniform(22.0, 38.0), 1),
            "moisture_target_pct": round(rng.uniform(45.0, 62.0), 1),
            "peak_temp_c_logged": round(rng.uniform(48.0, 67.0), 1),
            "process_duration_days": rng.randint(28, 95),
            "sewage_or_industrial_waste_excluded": True,
            "temperature_log_complete": rng.random() < 0.82,
        })
        rows.append(r)
    datasets["compost_production_scenarios"] = pd.DataFrame(rows)
    cmp_ids = [r["compost_prod_id"] for r in rows]

    # 11. compost_quality_scenarios (200)
    rows = []
    for i in range(1, 201):
        r = base_cols("CMQ", i)
        cn = round(rng.uniform(11.0, 29.0), 1)
        ph = round(rng.uniform(5.8, 8.2), 2)
        heavy_pass = rng.random() < 0.90
        pathogen_pass = rng.random() < 0.86
        sni_ok = (10.0 <= cn <= 20.0) and (6.8 <= ph <= 7.49) and heavy_pass and pathogen_pass
        r.update({
            "compost_quality_id": r["record_id"],
            "compost_prod_id": rng.choice(cmp_ids),
            "cn_ratio_final": cn,
            "ph_final": ph,
            "c_organic_pct": round(rng.uniform(12.0, 31.0), 1),
            "moisture_final_pct": round(rng.uniform(15.0, 48.0), 1),
            "heavy_metals_within_limit": heavy_pass,
            "pathogen_screen_pass": pathogen_pass,
            "maturity_status": "MATURE_TESTED" if (heavy_pass and pathogen_pass and cn <= 25.0) else "HOLD_RETEST_REQUIRED",
            "sni_19_7030_2004_match": sni_ok,
            "kepmentan_261_2019_ref_note": "REFERENCE_ONLY_LAB_CERT_REQUIRED",
            "truthful_label_flag": True,
        })
        rows.append(r)
    datasets["compost_quality_scenarios"] = pd.DataFrame(rows)

    # 12. organic_amendment_product_scenarios (150)
    rows = []
    for i in range(1, 151):
        r = base_cols("AMD", i)
        r.update({
            "amendment_id": r["record_id"],
            "community_id": rng.choice(com_ids),
            "product_type": rng.choice(["mature_compost", "vermicompost", "biochar_verified_feedstock", "mulch_blend"]),
            "unit_price_idr_per_kg": rng.choice([800, 1200, 1800, 2500, 3500]),
            "unit_cost_idr_per_kg": rng.choice([600, 900, 1300, 1900, 2600]),
            "permentan_01_2019_registration_check": rng.choice(["EXEMPT_NON_COMMERCIAL_INTERNAL", "REGISTRATION_REQUIRED_CHECK", "PENDING_REGULATORY_REVIEW"]),
            "safety_clearance_flag": rng.random() < 0.88,
        })
        rows.append(r)
    datasets["organic_amendment_product_scenarios"] = pd.DataFrame(rows)

    # 13. regenerative_farming_scenarios (250)
    rows = []
    for i in range(1, 251):
        r = base_cols("REG", i)
        tenure = rng.choice(tenure_types)
        r.update({
            "regen_scenario_id": r["record_id"],
            "soil_profile_id": rng.choice(shp_ids),
            "practice_type": rng.choice(["cover_cropping", "crop_rotation", "intercropping", "reduced_tillage", "mulching", "green_manure", "contour_farming"]),
            "tenure_type": tenure,
            "tenure_security_fit": "LOW_NEEDS_LEASE_PROTECTION" if tenure == "TENANT_SHARECROPPER" else "MODERATE_TO_HIGH",
            "transition_cost_idr_ha": rng.randint(500000, 3800000),
            "short_term_yield_dip_risk": rng.choice(["low", "moderate", "high"]),
            "expected_horizon_seasons": rng.randint(2, 8),
        })
        rows.append(r)
    datasets["regenerative_farming_scenarios"] = pd.DataFrame(rows)

    # 14. erosion_land_degradation_scenarios (200)
    rows = []
    for i in range(1, 201):
        r = base_cols("ERO", i)
        r.update({
            "erosion_scenario_id": r["record_id"],
            "soil_profile_id": rng.choice(shp_ids),
            "erosion_type": rng.choice(["sheet", "rill", "gully", "wind", "slope_slump"]),
            "measure_type": rng.choice(["contour_vegetation", "vegetative_barrier", "ground_cover", "drainage_swale", "riparian_buffer", "engineered_terrace"]),
            "qualified_engineering_review_required": rng.random() < 0.35,
            "estimated_cost_idr_ha": rng.randint(750000, 7500000),
            "risk_reduction_band": rng.choice(["low", "moderate", "high"]),
        })
        rows.append(r)
    datasets["erosion_land_degradation_scenarios"] = pd.DataFrame(rows)

    # 15. soil_water_resilience_scenarios (200)
    rows = []
    for i in range(1, 201):
        r = base_cols("SWR", i)
        r.update({
            "water_resilience_id": r["record_id"],
            "soil_profile_id": rng.choice(shp_ids),
            "intervention_type": rng.choice(["organic_matter_build", "mulch_retention", "cover_crop_infiltration", "rainwater_harvest_bund", "riparia_buffer"]),
            "infiltration_gain_est_pct": round(rng.uniform(5.0, 40.0), 1),
            "drought_buffer_days_est": rng.randint(2, 14),
            "no_zero_risk_overclaim_flag": True,
            "linked_agent_ids": "23,54,55,62",
        })
        rows.append(r)
    datasets["soil_water_resilience_scenarios"] = pd.DataFrame(rows)

    # 16. agroforestry_scenarios (150)
    rows = []
    for i in range(1, 151):
        r = base_cols("AGF", i)
        r.update({
            "agroforestry_scenario_id": r["record_id"],
            "community_id": rng.choice(com_ids),
            "system_type": rng.choice(["boundary_planting", "multistrata_soil_guard", "riparian_restoration", "alley_cropping"]),
            "tenure_security_status": rng.choice(["SECURE_LONG_TERM", "SHORT_LEASE_RISK", "ADAT_GOVERNED"]),
            "invasive_species_excluded": True,
            "natural_forest_clearance_excluded": True,
            "benefit_sharing_flag": True,
            "owner_boundary_note": "SOIL_INTERACTION_ONLY_NO_AGENT_66_DOUBLE_COUNT",
        })
        rows.append(r)
    datasets["agroforestry_scenarios"] = pd.DataFrame(rows)

    # 17. crop_livestock_nutrient_cycle_scenarios (150)
    rows = []
    for i in range(1, 151):
        r = base_cols("CLN", i)
        r.update({
            "nutrient_cycle_id": r["record_id"],
            "community_id": rng.choice(com_ids),
            "input_stream": rng.choice(["composted_manure", "biogas_digestate", "bedding_plus_straw"]),
            "treatment_verified_flag": rng.random() < 0.80,
            "untreated_raw_manure_blocked": True,
            "application_buffer_days": rng.randint(30, 120),
            "food_safety_risk_band": rng.choice(["low", "moderate", "high_requires_hold"]),
            "owner_boundary_note": "NUTRIENT_LOOP_ONLY_NO_AGENT_68_DOUBLE_COUNT",
        })
        rows.append(r)
    datasets["crop_livestock_nutrient_cycle_scenarios"] = pd.DataFrame(rows)

    # 18. youth_soil_employment_profiles (400) — exact 15 lawful paid roles
    roles_15 = [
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
    rows = []
    for i in range(1, 401):
        r = base_cols("JOB", i)
        cid = rng.choice(com_ids)
        rows.append({
            **r,
            "employment_profile_id": r["record_id"],
            "community_id": cid,
            "role_name": roles_15[(i - 1) % len(roles_15)],
            "employer_type": rng.choice(["farmer_cooperative", "local_service_enterprise", "commissioned_public_programme", "verified_farm_buyer"]),
            "is_paid_lawful_role": True,
            "unpaid_volunteer_flag": False,
            "monthly_remuneration_idr_est": rng.choice([2200000, 2500000, 2850000, 3200000, 3600000]),
            "payment_schedule": rng.choice(["biweekly", "monthly"]),
            "ppe_provided_flag": True,
            "supervision_assigned_flag": True,
            "labour_protection_status": "SYNTHETIC_COMPLIANT_CONTRACT_MODEL",
            "grievance_channel_id": f"GRV-LAB-{com_ids.index(cid)+1:03d}",
        })
    datasets["youth_soil_employment_profiles"] = pd.DataFrame(rows)

    # 19. soil_literacy_scenarios (200)
    rows = []
    for i in range(1, 201):
        r = base_cols("LIT", i)
        r.update({
            "literacy_scenario_id": r["record_id"],
            "community_id": rng.choice(com_ids),
            "topic_domain": rng.choice(["soil_testing_basics", "organic_matter_composting", "erosion_control", "input_label_rights", "soil_data_ownership", "safe_labour_grievance"]),
            "language": "id-ID_plain_language",
            "delivery_format": rng.choice(["community_workshop", "illustrated_card", "audio_whatsapp_brief", "cooperative_clinic"]),
            "not_a_legal_or_agronomy_substitute_flag": True,
        })
        rows.append(r)
    datasets["soil_literacy_scenarios"] = pd.DataFrame(rows)

    # 20. inclusion_scenarios (200)
    rows = []
    for i in range(1, 201):
        r = base_cols("INC", i)
        cid = rng.choice(com_ids)
        r.update({
            "inclusion_scenario_id": r["record_id"],
            "community_id": cid,
            "priority_group": rng.choice(["smallholders", "tenant_farmers", "women_producers", "rural_youth", "persons_with_disabilities", "adat_communities", "remote_villages"]),
            "barrier_type": rng.choice(["land_tenure", "credit_access", "information_gap", "physical_accessibility", "governance_exclusion"]),
            "fpic_status": rng.choice(fpic_options),
            "benefit_sharing_flag": True,
            "accessibility_accommodation_flag": rng.random() < 0.85,
            "grievance_channel_id": f"GRV-COM-{com_ids.index(cid)+1:03d}",
        })
        rows.append(r)
    datasets["inclusion_scenarios"] = pd.DataFrame(rows)

    # 21. soil_restoration_enterprise_scenarios (200)
    rows = []
    for i in range(1, 201):
        r = base_cols("ENT", i)
        rev = rng.randint(8000000, 45000000)
        cost = int(rev * rng.uniform(0.68, 1.08))
        r.update({
            "enterprise_scenario_id": r["record_id"],
            "community_id": rng.choice(com_ids),
            "service_line": rng.choice(["compost_production", "soil_sample_admin", "mulch_production", "biomass_collection", "cover_crop_service", "erosion_prevention", "restoration_monitoring"]),
            "ownership_model": rng.choice(["cooperative", "bumdes_unit", "youth_micro_enterprise"]),
            "verified_paying_customer_flag": rng.random() < 0.78,
            "quarterly_revenue_idr_est": rev,
            "quarterly_cost_idr_est": cost,
            "break_even_viable_flag": rev >= cost,
            "transparent_pricing_flag": True,
        })
        rows.append(r)
    datasets["soil_restoration_enterprise_scenarios"] = pd.DataFrame(rows)

    # 22. agricultural_input_cost_scenarios (200)
    rows = []
    for i in range(1, 201):
        r = base_cols("INP", i)
        base_spend = rng.randint(1500000, 8500000)
        delta_pct = round(rng.uniform(-28.0, 12.0), 1)
        r.update({
            "input_cost_scenario_id": r["record_id"],
            "community_id": rng.choice(com_ids),
            "crop_name": rng.choice(crops),
            "baseline_input_spend_idr_ha": base_spend,
            "transition_extra_labour_idr_ha": rng.randint(250000, 1600000),
            "estimated_input_delta_pct": delta_pct,
            "debt_risk_band": rng.choice(["low", "moderate", "high"]),
            "no_guaranteed_savings_flag": True,
        })
        rows.append(r)
    datasets["agricultural_input_cost_scenarios"] = pd.DataFrame(rows)

    # 23. contamination_safety_scenarios (200)
    rows = []
    for i in range(1, 201):
        r = base_cols("SAF", i)
        cid = rng.choice(com_ids)
        haz = rng.choice(["heavy_metals", "pathogens", "chemical_residue", "salinity", "biohazard_dust", "manual_handling_ergonomics", "machinery_hazard", "unknown_industrial_waste"])
        blocked = haz == "unknown_industrial_waste"
        r.update({
            "safety_scenario_id": r["record_id"],
            "community_id": cid,
            "hazard_category": haz,
            "severity_level": "CRITICAL_STOP_WORK" if blocked else rng.choice(["low", "moderate", "high"]),
            "material_excluded_flag": blocked or rng.random() < 0.25,
            "liability_referral_authority": rng.choice(["DLH_LOCAL", "DINAS_PERTANIAN", "DISNAKER_K3", "BPK_OR_OMBUDSMAN"]),
            "non_retaliation_safeguard_flag": True,
            "grievance_channel_id": f"GRV-SAF-{com_ids.index(cid)+1:03d}",
        })
        rows.append(r)
    datasets["contamination_safety_scenarios"] = pd.DataFrame(rows)

    # 24. policy_investment_scenarios (150)
    rows = []
    for i in range(1, 151):
        r = base_cols("POLI", i)
        r.update({
            "policy_investment_id": r["record_id"],
            "programme_focus": rng.choice(["soil_testing_subsidy", "compost_unit_grant", "extension_capacity", "erosion_rehab", "youth_paid_stewardship"]),
            "budget_idr_band": rng.choice(["100M-500M", "500M-2B", "2B-10B"]),
            "distributional_equity_score_0_1": round(rng.uniform(0.35, 0.92), 2),
            "capture_fraud_risk_band": rng.choice(["low", "moderate", "high"]),
            "additionality_score_0_1": round(rng.uniform(0.30, 0.90), 2),
            "maintenance_funding_secured_flag": rng.random() < 0.65,
        })
        rows.append(r)
    datasets["policy_investment_scenarios"] = pd.DataFrame(rows)

    # 25. regulatory_instruments (150) — seeded with verified Phase 1 anchors + synthetic slots
    verified_anchors = [
        ("UU No. 37 Tahun 2014", "Konservasi Tanah dan Air", "DPR & Presiden RI", "2014-10-17", "IN_FORCE", "https://peraturan.bpk.go.id/Details/38775/uu-no-37-tahun-2014"),
        ("UU No. 41 Tahun 2009", "Perlindungan Lahan Pertanian Pangan Berkelanjutan (PLP2B)", "DPR & Presiden RI", "2009-10-14", "AMENDED_BY_UU_6_2023", "https://peraturan.bpk.go.id/Details/38786/uu-no-41-tahun-2009"),
        ("UU No. 22 Tahun 2019", "Sistem Budi Daya Pertanian Berkelanjutan", "DPR & Presiden RI", "2019-10-18", "AMENDED_BY_UU_6_2023", "https://peraturan.bpk.go.id/Details/123688/uu-no-22-tahun-2019"),
        ("UU No. 32 Tahun 2009", "Perlindungan dan Pengelolaan Lingkungan Hidup (PPLH)", "DPR & Presiden RI", "2009-10-03", "AMENDED_BY_UU_6_2023", "https://peraturan.bpk.go.id/Details/38771/uu-no-32-tahun-2009"),
        ("PP No. 22 Tahun 2021", "Penyelenggaraan Perlindungan dan Pengelolaan Lingkungan Hidup", "Presiden RI", "2021-02-02", "IN_FORCE", "https://peraturan.bpk.go.id/Details/161852/pp-no-22-tahun-2021"),
        ("Permentan No. 01 Tahun 2019", "Pendaftaran Pupuk Organik, Pupuk Hayati dan Pembenah Tanah", "Kementerian Pertanian", "2019-01-07", "IN_FORCE_REVOKES_70_2011", "https://peraturan.bpk.go.id/Details/161054/permentan-no-01-tahun-2019"),
        ("Kepmentan No. 261/KPTS/SR.310/M/4/2019", "Persyaratan Teknis Minimal Pupuk Organik, Pupuk Hayati, dan Pembenah Tanah", "Kementerian Pertanian", "2019-04-01", "ACTIVE_TECHNICAL_REF", "https://psp.pertanian.go.id/storage/844/24.-Petunjuk-Teknis-Pengadaan-Pupuk-Organik-Hayati-Mendukung-Peningkatan-Produksi-Tanaman-Pangan.pdf"),
        ("UU No. 16 Tahun 2006", "Sistem Penyuluhan Pertanian, Perikanan, dan Kehutanan", "DPR & Presiden RI", "2006-11-15", "IN_FORCE", "https://peraturan.bpk.go.id/Details/40187/uu-no-16-tahun-2006"),
        ("UU No. 27 Tahun 2022", "Pelindungan Data Pribadi", "DPR & Presiden RI", "2022-10-17", "IN_FORCE", "https://peraturan.bpk.go.id/Details/229798/uu-no-27-tahun-2022"),
        ("SNI 19-7030-2004", "Spesifikasi Kompos dari Sampah Organik Domestik", "BSN", "2004-01-01", "REFERENCE_STANDARD", "https://ejournal.brin.go.id/JTL/article/download/5769/4231"),
    ]
    rows = []
    for i in range(1, 151):
        r = base_cols("LAW", i)
        if i <= len(verified_anchors):
            code, title, auth, pub, status, url = verified_anchors[i - 1]
            r.update({
                "instrument_id": r["record_id"],
                "instrument_code": code,
                "official_title": title,
                "issuing_authority": auth,
                "publication_date": pub,
                "effective_status": status,
                "official_url": url,
                "retrieval_date": "2026-12-18",
                "verification_status": "VERIFIED_PHASE_1_JDIH",
                "provenance_status": "VERIFIED_OFFICIAL_METADATA",
                "synthetic_flag": False,
                "data_origin": "OFFICIAL_PUBLIC_JDIH_20261218",
            })
        else:
            r.update({
                "instrument_id": r["record_id"],
                "instrument_code": f"SYN-REG-{i:03d}",
                "official_title": f"Synthetic Placeholder Sub-Regulation {i:03d}",
                "issuing_authority": rng.choice(["Pemerintah Daerah (Synthetic)", "Kementerian Pertanian (Synthetic)", "KLHK (Synthetic)", "Kemenaker (Synthetic)"]),
                "publication_date": f"{rng.randint(2015, 2026)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
                "effective_status": "SYNTHETIC_PLACEHOLDER_NOT_LAW",
                "official_url": "",
                "retrieval_date": "2026-12-18",
                "verification_status": "UNVERIFIED_SYNTHETIC_SLOT",
            })
        rows.append(r)
    datasets["regulatory_instruments"] = pd.DataFrame(rows)
    law_ids = [r["instrument_id"] for r in rows]

    # 26. regulatory_provisions (300)
    rows = []
    for i in range(1, 301):
        r = base_cols("PRV", i)
        lid = law_ids[(i - 1) % len(law_ids)]
        r.update({
            "provision_id": r["record_id"],
            "instrument_id": lid,
            "article_ref": f"Synthetic Provision Ref {i:03d}",
            "topic_tag": rng.choice(["soil_conservation", "compost_quality", "environmental_liability", "land_tenure", "extension", "data_privacy", "occupational_safety"]),
            "justice_implication_summary": "Operational mapping placeholder requiring licensed legal review.",
        })
        rows.append(r)
    datasets["regulatory_provisions"] = pd.DataFrame(rows)

    # 27. evidence_records (300)
    rows = []
    for i in range(1, 301):
        r = base_cols("EVI", i)
        r.update({
            "evidence_id": r["record_id"],
            "source_category": rng.choice(["scientific_literature_placeholder", "synthetic_soil_sim", "policy_benchmark_placeholder", "official_standard_note"]),
            "confidence_band": rng.choice(["low", "moderate", "high_verified_only"]),
            "citation_needed_flag": True,
            "summary_note": "Strictly synthetic evidence slot; never present as field measurement.",
        })
        rows.append(r)
    datasets["evidence_records"] = pd.DataFrame(rows)

    # 28. policy_interventions (200)
    scenario_templates = [
        "conventional_input_intensive_baseline",
        "equitable_soil_testing_access",
        "soil_test_informed_unbiased_nutrient_mgmt",
        "fair_organic_residue_recovery",
        "community_compost_production",
        "cooperative_compost_production",
        "compost_quality_assurance_and_labelling",
        "mulching_and_ground_cover",
        "cover_cropping",
        "crop_rotation",
        "reduced_soil_disturbance",
        "safe_crop_livestock_nutrient_cycling",
        "erosion_prevention",
        "tenure_secure_agroforestry",
        "soil_water_retention",
        "contaminated_residue_exclusion_liability",
        "community_owned_soil_restoration_enterprises",
        "youth_soil_testing_support_employment",
        "youth_compost_enterprise_employment",
        "integrated_soil_justice_and_youth_employment",
    ]
    rows = []
    for i in range(1, 201):
        r = base_cols("INTV", i)
        r.update({
            "intervention_id": r["record_id"],
            "scenario_family": scenario_templates[(i - 1) % len(scenario_templates)],
            "community_id": rng.choice(com_ids),
            "estimated_cost_idr_ha": rng.randint(400000, 6200000),
            "decent_paid_jobs_est": rng.randint(0, 12),
            "equity_safeguard_flag": True,
            "environmental_safeguard_flag": True,
            "uncertainty_band": rng.choice(["low", "moderate", "high"]),
        })
        rows.append(r)
    datasets["policy_interventions"] = pd.DataFrame(rows)

    # 29. evaluation_indicators (150)
    rows = []
    for i in range(1, 151):
        r = base_cols("IND", i)
        r.update({
            "indicator_id": r["record_id"],
            "dimension": rng.choice(["soil_health", "environmental_safeguard", "household_cost_debt", "enterprise_viability", "decent_youth_employment", "fpic_inclusion", "grievance_accountability"]),
            "metric_name": f"synthetic_indicator_{i:03d}",
            "unit": rng.choice(["pct", "idr_ha", "t_ha_yr", "job_count", "score_0_1", "days"]),
            "direction": rng.choice(["higher_is_better", "lower_is_better", "target_band"]),
            "target_model_value": round(rng.uniform(0.1, 100.0), 2),
        })
        rows.append(r)
    datasets["evaluation_indicators"] = pd.DataFrame(rows)

    return datasets


def dtype_to_json_schema(series: pd.Series) -> dict[str, Any]:
    if pd.api.types.is_bool_dtype(series):
        return {"type": "boolean"}
    if pd.api.types.is_integer_dtype(series):
        return {"type": "integer"}
    if pd.api.types.is_float_dtype(series):
        return {"type": "number"}
    return {"type": "string"}


def write_outputs(datasets: dict[str, pd.DataFrame]) -> dict[str, Any]:
    csv_dir = BASE_DIR / "data/synthetic/csv"
    pq_dir = BASE_DIR / "data/synthetic/parquet"
    schema_dir = BASE_DIR / "data/schemas"
    manifest_dir = BASE_DIR / "data/manifests"

    duck_path = BASE_DIR / "data/synthetic/carye_sh_rfslsmea.duckdb"
    sqlite_path = BASE_DIR / "data/synthetic/carye_sh_rfslsmea.sqlite"
    if duck_path.exists():
        duck_path.unlink()
    if sqlite_path.exists():
        sqlite_path.unlink()

    con_duck = duckdb.connect(str(duck_path))
    con_sql = sqlite3.connect(str(sqlite_path))

    manifest_files = []
    inventory_rows = []
    total_rows = 0

    for name, df in datasets.items():
        csv_path = csv_dir / f"{name}.csv"
        pq_path = pq_dir / f"{name}.parquet"
        df.to_csv(csv_path, index=False)
        df.to_parquet(pq_path, index=False)

        con_duck.register("tmp_df", df)
        con_duck.execute(f'CREATE TABLE "{name}" AS SELECT * FROM tmp_df')
        con_duck.unregister("tmp_df")
        df.to_sql(name, con_sql, index=False, if_exists="replace")

        schema_obj = {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "title": name,
            "type": "object",
            "schema_version": SCHEMA_VERSION,
            "properties": {col: dtype_to_json_schema(df[col]) for col in df.columns},
            "required": ["record_id", "data_origin", "synthetic_flag", "created_at", "schema_version", "provenance_status"],
        }
        schema_path = schema_dir / f"{name}.schema.json"
        schema_path.write_text(json.dumps(schema_obj, indent=2), encoding="utf-8")

        for p, fmt in [(csv_path, "csv"), (pq_path, "parquet"), (schema_path, "json_schema")]:
            manifest_files.append({
                "dataset": name,
                "format": fmt,
                "path": str(p.relative_to(BASE_DIR)),
                "sha256": sha256_file(p),
                "bytes": p.stat().st_size,
            })

        total_rows += len(df)
        inventory_rows.append({
            "dataset": name,
            "row_count": len(df),
            "col_count": len(df.columns),
            "primary_key": "record_id",
            "synthetic_only_default": True if name != "regulatory_instruments" else "MIXED_10_VERIFIED_JDIH_140_SYNTHETIC",
        })

    con_duck.close()
    con_sql.close()

    # Knowledge Graph portable schema (aligned with Agent 64)
    kg_schema = {
        "agent_id": "CARYE-SH-SJ-RFSLSMEA-v1.0",
        "micro_agent_number": 63,
        "schema_version": SCHEMA_VERSION,
        "node_types": [
            "RuralCommunity", "ProducerSegment", "YouthSegment", "SoilCategory",
            "SoilHealthProfile", "DegradationScenario", "SoilTestingPathway",
            "NutrientScenario", "BiomassResource", "CompostBatch", "CompostQuality",
            "OrganicAmendment", "RegenerativePractice", "ErosionControl",
            "WaterResilience", "AgroforestryLink", "NutrientCycle", "YouthPaidRole",
            "SoilEnterprise", "ContaminationHazard", "RegulatoryInstrument",
            "RegulatoryProvision", "PolicyIntervention", "GrievanceChannel",
        ],
        "edge_types": [
            "LOCATED_IN", "HAS_SOIL_PROFILE", "AFFECTED_BY_DEGRADATION",
            "USES_BIOMASS", "PRODUCES_COMPOST", "VERIFIED_BY_QUALITY",
            "APPLIES_PRACTICE", "MITIGATES_EROSION", "BUFFERS_WATER",
            "EMPLOYS_YOUTH_PAID", "OPERATED_BY_ENTERPRISE", "GOVERNED_BY",
            "CONTAINS_PROVISION", "HAS_FPIC_STATUS", "HAS_BENEFIT_SHARING",
            "HAS_GRIEVANCE_CHANNEL", "REFERRED_FOR_LIABILITY", "ALIGNED_WITH_AGENT",
        ],
    }
    kg_path = schema_dir / "knowledge_graph_schema.json"
    kg_path.write_text(json.dumps(kg_schema, indent=2), encoding="utf-8")

    # Manifests
    manifest = {
        "agent": "CARYE-SH-SJ-RFSLSMEA v1.0",
        "micro_agent_number": 63,
        "seed": SEED,
        "created_at": CREATED_AT,
        "schema_version": SCHEMA_VERSION,
        "dataset_count": len(datasets),
        "total_rows": total_rows,
        "duckdb_sha256": sha256_file(duck_path),
        "sqlite_sha256": sha256_file(sqlite_path),
        "files": manifest_files,
    }
    (manifest_dir / "sha256_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    pd.DataFrame(inventory_rows).to_csv(manifest_dir / "dataset_inventory.csv", index=False)

    return {"dataset_count": len(datasets), "total_rows": total_rows}


def write_scaffold_and_governance() -> None:
    (BASE_DIR / "README.md").write_text(
        "# CARYE-SH-RFSLSMEA (Micro-Agent 63)\n\n"
        "**Community Affordable Rural Youth Soil Justice, Regenerative Farming, Soil Restoration & Sustainable Land Stewardship Employment Agent (`v1.0`)**\n\n"
        "- **Status:** Phase 2 Complete (Schema, Governance & Synthetic Pilot Build; seed `20261218`).\n"
        "- **Data Integrity:** Strictly synthetic pilot (`synthetic_flag=True`, zero real PII, zero fieldwork). Only the first 10 rows of `regulatory_instruments` carry verified public JDIH metadata retrieved on `2026-12-18`.\n"
        "- **Locked Actions:** Fieldwork, soil sampling, community outreach, FPIC execution, lab testing, and public dataset publishing remain LOCKED pending separate written human approval.\n",
        encoding="utf-8",
    )
    (BASE_DIR / "LICENSE").write_text("Apache-2.0 License (Code & Schemas) / Synthetic Data Notice: Non-Field Pilot Only\n", encoding="utf-8")
    (BASE_DIR / "CITATION.cff").write_text(
        "cff-version: 1.2.0\n"
        "title: CARYE-SH-SJ-RFSLSMEA v1.0 (Micro-Agent 63)\n"
        "message: If you use this synthetic pilot architecture, please cite it as below.\n"
        "version: 1.0.0\n"
        "date-released: 2026-12-18\n",
        encoding="utf-8",
    )
    (BASE_DIR / "CHANGELOG.md").write_text(
        "# Changelog\n\n"
        "## 1.0.0 — 2026-12-18\n"
        "- Phase 1 read-only environment & legal-anchor audit completed.\n"
        "- Phase 2 scaffold, 29 normalized schemas, governance registers, SHA-256 manifest, and deterministic synthetic pilot (seed `20261218`) built.\n",
        encoding="utf-8",
    )
    (BASE_DIR / "pyproject.toml").write_text(
        "[project]\n"
        'name = "carye-sh-rfslsmea"\n'
        'version = "1.0.0"\n'
        'description = "JPAIS Micro-Agent 63 — Soil Justice & Rural Youth Stewardship (Synthetic Pilot)"\n'
        'requires-python = ">=3.11"\n',
        encoding="utf-8",
    )
    (BASE_DIR / "requirements.txt").write_text(
        "pandas>=2.2\nnumpy>=2.0\nduckdb>=1.0\npyarrow>=15.0\npydantic>=2.0\njsonschema>=4.0\nmatplotlib>=3.8\npytest>=8.0\nopenpyxl>=3.1\n",
        encoding="utf-8",
    )
    (BASE_DIR / "src/carye_sh_rfslsmea/__init__.py").write_text('"""CARYE-SH-SJ-RFSLSMEA v1.0 package."""\n', encoding="utf-8")

    # Governance registers
    with (BASE_DIR / "governance/approval_register.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["gate_id", "phase_or_action", "status", "approved_by", "date", "notes"])
        w.writerow(["GATE-01", "Phase 1 Read-Only Audit", "APPROVED_COMPLETE", "User", "2026-12-18", "Local audit & JDIH check complete"])
        w.writerow(["GATE-02", "Phase 2 Schema, Governance & Synthetic Pilot", "APPROVED_COMPLETE", "User", "2026-12-18", "Seed 20261218, synthetic only"])
        w.writerow(["GATE-03", "Phase 3 Module Implementation & Simulations", "PENDING_APPROVAL", "", "", "Requires explicit approval"])
        w.writerow(["GATE-04", "Phase 4 Automated QA (220+ pytest) & 19 Reports", "LOCKED", "", "", "Follows Phase 3"])
        w.writerow(["GATE-05", "Phase 5 Portal & Private Archival", "LOCKED", "", "", "Public flip requires separate lock release"])
        w.writerow(["GATE-06", "Fieldwork / Soil Sampling / FPIC Execution / Outreach", "LOCKED", "", "", "Strictly prohibited without written human auth"])

    with (BASE_DIR / "governance/data_provenance_register.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["source_id", "category", "origin", "synthetic_flag", "verification_status", "notes"])
        w.writerow(["SRC-001", "Synthetic Pilot", DATA_ORIGIN, "true", "SYNTHETIC_ONLY", "29 normalized CSV/Parquet tables in DuckDB/SQLite"])
        w.writerow(["SRC-002", "Official Legal Metadata", "JDIH BPK / Kementan / BRIN", "false", "VERIFIED_2026-12-18", "10 core anchor rows in regulatory_instruments"])

    with (BASE_DIR / "governance/fpic_and_grievance_register.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["channel_id", "scope", "community_id", "fpic_status", "non_retaliation", "status"])
        for i in range(1, 13):
            w.writerow([f"GRV-COM-{i:03d}", "Community / Tenure / FPIC", f"COM-{i:05d}", "LOCKED_SYNTHETIC", "true", "DESIGNED_NOT_ACTIVE"])
            w.writerow([f"GRV-LAB-{i:03d}", "Youth Labour / Wages / PPE", f"COM-{i:05d}", "NOT_APPLICABLE", "true", "DESIGNED_NOT_ACTIVE"])
            w.writerow([f"GRV-SAF-{i:03d}", "Contamination / Safety / Liability", f"COM-{i:05d}", "NOT_APPLICABLE", "true", "DESIGNED_NOT_ACTIVE"])

    with (BASE_DIR / "governance/risk_register.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["risk_id", "domain", "severity", "mitigation", "status"])
        w.writerow(["RSK-01", "Contamination & Pathogens", "CRITICAL", "Exclude sewage/industrial waste; lab verification gate", "ACTIVE_CONTROL"])
        w.writerow(["RSK-02", "Legal Currency", "HIGH", "Track UU 6/2023 amendments & Permentan 01/2019 revoking 70/2011", "ACTIVE_CONTROL"])
        w.writerow(["RSK-03", "Land Tenure & Adat FPIC", "HIGH", "Mandatory tenure disaggregation & locked FPIC flag", "ACTIVE_CONTROL"])
        w.writerow(["RSK-04", "Labour Exploitation", "HIGH", "is_paid_lawful_role=True, unpaid_volunteer_flag=False", "ACTIVE_CONTROL"])
        w.writerow(["RSK-05", "Data Privacy (UU PDP)", "HIGH", "Zero real PII; farmer/cooperative soil data ownership", "ACTIVE_CONTROL"])
        w.writerow(["RSK-06", "Double-Counting (64-69)", "MEDIUM", "Explicit owner_boundary_note tags against Agents 66 & 68", "ACTIVE_CONTROL"])

    (BASE_DIR / "governance/publication_checklist.md").write_text(
        "# Publication & Governance Checklist (Micro-Agent 63)\n\n"
        "- [x] Phase 1 Read-Only Audit completed\n"
        "- [x] Phase 2 29-table synthetic pilot & SHA-256 manifest generated\n"
        "- [ ] Phase 3 16+ Python module packages & 20+ policy simulations\n"
        "- [ ] Phase 4 220+ automated `pytest` tests passing\n"
        "- [ ] Phase 5 19 required reports & static portal\n"
        "- [ ] LOCKED: Real fieldwork, soil sampling, FPIC execution, and public dataset flips\n",
        encoding="utf-8",
    )

    (BASE_DIR / "docs/DATA_DICTIONARY.md").write_text(
        "# Data Dictionary Summary — CARYE-SH-SJ-RFSLSMEA v1.0\n\n"
        "All 29 normalized relational datasets live under `data/synthetic/csv/`, `data/synthetic/parquet/`, "
        "`data/synthetic/carye_sh_rfslsmea.duckdb`, and `data/synthetic/carye_sh_rfslsmea.sqlite`.\n"
        "Machine-readable JSON Schemas are stored in `data/schemas/*.schema.json`.\n",
        encoding="utf-8",
    )

    # Notebook placeholders 01-09
    nb_titles = [
        "01_legal_regulatory_observatory",
        "02_soil_health_and_testing_access",
        "03_biomass_commons_and_compost_qa",
        "04_regenerative_erosion_water_stewardship",
        "05_crop_livestock_and_agroforestry_boundaries",
        "06_decent_youth_employment_15_roles",
        "07_enterprise_viability_and_input_debt",
        "08_contamination_fpic_and_grievance",
        "09_policy_simulation_and_jpais_integration",
    ]
    for t in nb_titles:
        nb_json = {
            "cells": [
                {"cell_type": "markdown", "metadata": {}, "source": [f"# {t}\n", "Phase 2 scaffold — Phase 3 analysis pending approval."]}
            ],
            "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}},
            "nbformat": 4,
            "nbformat_minor": 5,
        }
        (BASE_DIR / f"notebooks/{t}.ipynb").write_text(json.dumps(nb_json, indent=2), encoding="utf-8")


def main() -> None:
    rng = random.Random(SEED)
    ensure_dirs()
    write_scaffold_and_governance()
    datasets = generate_datasets(rng)
    stats = write_outputs(datasets)
    print(f"PHASE 2 COMPLETE: {stats['dataset_count']} datasets, {stats['total_rows']} total rows generated.")


if __name__ == "__main__":
    main()
