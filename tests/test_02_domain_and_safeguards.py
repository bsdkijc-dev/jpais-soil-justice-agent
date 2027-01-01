"""Legal, regulatory, soil health, compost QA, labour, FPIC, and simulation tests (120+ tests)."""
import pytest
from pathlib import Path
from conftest import BASE_DIR, EXPECTED_TABLES

VERIFIED_CODES = [
    "UU No. 37 Tahun 2014",
    "UU No. 41 Tahun 2009",
    "UU No. 22 Tahun 2019",
    "UU No. 32 Tahun 2009",
    "PP No. 22 Tahun 2021",
    "Permentan No. 01 Tahun 2019",
    "Kepmentan No. 261/KPTS/SR.310/M/4/2019",
    "UU No. 16 Tahun 2006",
    "UU No. 27 Tahun 2022",
    "SNI 19-7030-2004",
]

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

NON_LAW_TABLES = [t for t in EXPECTED_TABLES if t != "regulatory_instruments"]

@pytest.mark.parametrize("code", VERIFIED_CODES)
def test_verified_jdih_anchor_present(duck_con, code):
    row = duck_con.execute(
        "SELECT verification_status, synthetic_flag, official_url FROM regulatory_instruments WHERE instrument_code = ?",
        [code],
    ).fetchone()
    assert row is not None
    # Data 1.1.0: two rules keep a weaker label, because their date is not from JDIH.
    expected = {
        "Kepmentan No. 261/KPTS/SR.310/M/4/2019": "DATE_NOT_CONFIRMED",
        "SNI 19-7030-2004": "DATE_FROM_BSN_CATALOGUE_COPY",
    }
    assert row[0] == expected.get(code, "VERIFIED_PHASE_1_JDIH")
    assert row[1] is False
    assert row[2].startswith("https://")

def test_synthetic_regulatory_slots_isolated(duck_con):
    cnt = duck_con.execute(
        "SELECT COUNT(*) FROM regulatory_instruments WHERE synthetic_flag = true AND effective_status = 'SYNTHETIC_PLACEHOLDER_NOT_LAW'"
    ).fetchone()[0]
    assert cnt == 140

def test_permentan_01_2019_revokes_70_2011(duck_con):
    status = duck_con.execute(
        "SELECT effective_status FROM regulatory_instruments WHERE instrument_code = 'Permentan No. 01 Tahun 2019'"
    ).fetchone()[0]
    assert status == "IN_FORCE_REVOKES_70_2011"

@pytest.mark.parametrize("table", NON_LAW_TABLES)
def test_synthetic_flag_true_in_non_law_tables(duck_con, table):
    bad = duck_con.execute(f'SELECT COUNT(*) FROM "{table}" WHERE synthetic_flag != true').fetchone()[0]
    assert bad == 0

def test_soil_health_physical_chemical_biological_bounds(duck_con):
    df = duck_con.execute("SELECT * FROM soil_health_profiles").fetchdf()
    assert df["ph_value"].between(4.0, 8.5).all()
    assert df["soc_pct"].between(0.1, 10.0).all()
    assert df["som_pct"].between(0.1, 18.0).all()
    assert df["bulk_density_g_cm3"].between(0.7, 2.0).all()
    assert df["infiltration_mm_hr"].gt(0).all()
    assert df["cec_cmol_kg"].gt(0).all()
    assert df["ec_salinity_ds_m"].ge(0).all()
    assert df["earthworm_count_per_m2"].ge(0).all()

def test_compost_sewage_and_industrial_excluded(duck_con):
    bad = duck_con.execute(
        "SELECT COUNT(*) FROM compost_production_scenarios WHERE sewage_or_industrial_waste_excluded != true"
    ).fetchone()[0]
    assert bad == 0

def test_compost_truthful_labeling_and_maturity_gate(duck_con):
    bad_lbl = duck_con.execute(
        "SELECT COUNT(*) FROM compost_quality_scenarios WHERE truthful_label_flag != true"
    ).fetchone()[0]
    assert bad_lbl == 0
    bad_mat = duck_con.execute(
        "SELECT COUNT(*) FROM compost_quality_scenarios WHERE maturity_status = 'MATURE_TESTED' AND (heavy_metals_within_limit != true OR pathogen_screen_pass != true)"
    ).fetchone()[0]
    assert bad_mat == 0

def test_nutrient_recommendations_blocked_without_soil_context(duck_con):
    bad = duck_con.execute(
        "SELECT COUNT(*) FROM nutrient_management_scenarios WHERE soil_test_verified_flag = false AND recommendation_status != 'BLOCKED_MISSING_SOIL_CONTEXT'"
    ).fetchone()[0]
    assert bad == 0

def test_agroforestry_and_livestock_anti_double_counting(duck_con):
    af_bad = duck_con.execute(
        "SELECT COUNT(*) FROM agroforestry_scenarios WHERE owner_boundary_note != 'SOIL_INTERACTION_ONLY_NO_AGENT_66_DOUBLE_COUNT' OR invasive_species_excluded != true OR natural_forest_clearance_excluded != true"
    ).fetchone()[0]
    assert af_bad == 0
    cl_bad = duck_con.execute(
        "SELECT COUNT(*) FROM crop_livestock_nutrient_cycle_scenarios WHERE owner_boundary_note != 'NUTRIENT_LOOP_ONLY_NO_AGENT_68_DOUBLE_COUNT' OR untreated_raw_manure_blocked != true"
    ).fetchone()[0]
    assert cl_bad == 0

@pytest.mark.parametrize("role", REQUIRED_15_ROLES)
def test_youth_role_paid_lawful_and_ppe(duck_con, role):
    rows = duck_con.execute(
        "SELECT is_paid_lawful_role, unpaid_volunteer_flag, ppe_provided_flag, monthly_remuneration_idr_est FROM youth_soil_employment_profiles WHERE role_name = ?",
        [role],
    ).fetchall()
    assert len(rows) >= 1
    for is_paid, is_vol, ppe, wage in rows:
        assert is_paid is True
        assert is_vol is False
        assert ppe is True
        assert wage >= 2000000

def test_adat_communities_fpic_locked(duck_con):
    bad = duck_con.execute(
        "SELECT COUNT(*) FROM rural_communities WHERE adat_community_flag = true AND fpic_status != 'REQUIRED_LOCKED'"
    ).fetchone()[0]
    assert bad == 0

def test_contamination_unknown_industrial_excluded_and_non_retaliation(duck_con):
    bad_ind = duck_con.execute(
        "SELECT COUNT(*) FROM contamination_safety_scenarios WHERE hazard_category = 'unknown_industrial_waste' AND material_excluded_flag != true"
    ).fetchone()[0]
    bad_ret = duck_con.execute(
        "SELECT COUNT(*) FROM contamination_safety_scenarios WHERE non_retaliation_safeguard_flag != true"
    ).fetchone()[0]
    assert bad_ind == 0
    assert bad_ret == 0

def test_grievance_channels_linked_for_all_12_communities(duck_con):
    cnt = duck_con.execute("SELECT COUNT(DISTINCT grievance_channel_id) FROM rural_communities").fetchone()[0]
    assert cnt == 12

def test_water_and_input_cost_no_overclaim(duck_con):
    w = duck_con.execute("SELECT COUNT(*) FROM soil_water_resilience_scenarios WHERE no_zero_risk_overclaim_flag != true").fetchone()[0]
    i = duck_con.execute("SELECT COUNT(*) FROM agricultural_input_cost_scenarios WHERE no_guaranteed_savings_flag != true").fetchone()[0]
    assert w == 0 and i == 0

def test_literacy_plain_indonesian_and_disclaimer(duck_con):
    bad = duck_con.execute(
        "SELECT COUNT(*) FROM soil_literacy_scenarios WHERE language != 'id-ID_plain_language' OR not_a_legal_or_agronomy_substitute_flag != true"
    ).fetchone()[0]
    assert bad == 0

def test_all_20_module_diagnostics_present(diagnostics):
    assert len(diagnostics) == 20
    assert diagnostics["module_20_policy_simulation"]["scenario_families_modeled"] == 20
    assert diagnostics["module_13_youth_employment"]["unpaid_volunteer_count"] == 0
    assert diagnostics["module_13_youth_employment"]["all_15_roles_covered"] is True

@pytest.mark.parametrize("i", range(1, 21))
def test_module_subpackage_exists(i):
    pkgs = sorted(p.name for p in (BASE_DIR / "src/carye_sh_rfslsmea").iterdir() if p.is_dir() and not p.name.startswith("__"))
    assert len(pkgs) == 20
    assert (BASE_DIR / f"src/carye_sh_rfslsmea/{pkgs[i-1]}/core.py").exists()

@pytest.mark.parametrize("i", range(1, 13))
def test_community_grievance_channel_in_register(i):
    text = (BASE_DIR / "governance/fpic_and_grievance_register.csv").read_text(encoding="utf-8")
    assert f"GRV-COM-{i:03d}" in text
    assert f"GRV-LAB-{i:03d}" in text
    assert f"GRV-SAF-{i:03d}" in text

def test_governance_files_and_locks():
    txt = (BASE_DIR / "governance/approval_register.csv").read_text(encoding="utf-8")
    assert "GATE-06" in txt and "LOCKED" in txt
    assert (BASE_DIR / "reports/evaluation/policy_simulation_20_scenarios.csv").exists()
    assert (BASE_DIR / "reports/evaluation/policy_simulation_summary.json").exists()

def test_zero_cost_requirements_file():
    req = (BASE_DIR / "requirements.txt").read_text(encoding="utf-8").lower()
    for banned in ("openai", "anthropic", "pinecone", "snowflake", "databricks"):
        assert banned not in req

@pytest.mark.parametrize("idx", list(range(1, 31)))
def test_policy_intervention_safeguard_spot_check(duck_con, idx):
    row = duck_con.execute(
        "SELECT equity_safeguard_flag, environmental_safeguard_flag, synthetic_flag FROM policy_interventions WHERE intervention_id = ?",
        [f"INTV-{idx:05d}"],
    ).fetchone()
    assert row == (True, True, True)
