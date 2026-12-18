"""Shared fixtures for CARYE-SH-SJ-RFSLSMEA v1.0 Phase 4 QA suite."""
from pathlib import Path
import json
import sqlite3
import duckdb
import pytest

BASE_DIR = Path(__file__).resolve().parents[1]
DUCKDB_PATH = BASE_DIR / "data/synthetic/carye_sh_rfslsmea.duckdb"
SQLITE_PATH = BASE_DIR / "data/synthetic/carye_sh_rfslsmea.sqlite"
MANIFEST_PATH = BASE_DIR / "data/manifests/sha256_manifest.json"
DIAG_PATH = BASE_DIR / "reports/evaluation/module_diagnostics.json"

EXPECTED_TABLES = {
    "rural_communities": 12,
    "aggregate_producer_segments": 600,
    "aggregate_youth_segments": 600,
    "agricultural_soil_categories": 120,
    "soil_health_profiles": 300,
    "soil_degradation_scenarios": 250,
    "soil_testing_access_scenarios": 200,
    "nutrient_management_scenarios": 250,
    "organic_biomass_resource_scenarios": 250,
    "compost_production_scenarios": 250,
    "compost_quality_scenarios": 200,
    "organic_amendment_product_scenarios": 150,
    "regenerative_farming_scenarios": 250,
    "erosion_land_degradation_scenarios": 200,
    "soil_water_resilience_scenarios": 200,
    "agroforestry_scenarios": 150,
    "crop_livestock_nutrient_cycle_scenarios": 150,
    "youth_soil_employment_profiles": 400,
    "soil_literacy_scenarios": 200,
    "inclusion_scenarios": 200,
    "soil_restoration_enterprise_scenarios": 200,
    "agricultural_input_cost_scenarios": 200,
    "contamination_safety_scenarios": 200,
    "policy_investment_scenarios": 150,
    "regulatory_instruments": 150,
    "regulatory_provisions": 300,
    "evidence_records": 300,
    "policy_interventions": 200,
    "evaluation_indicators": 150,
}

@pytest.fixture(scope="session")
def duck_con():
    con = duckdb.connect(str(DUCKDB_PATH), read_only=True)
    yield con
    con.close()

@pytest.fixture(scope="session")
def sqlite_con():
    con = sqlite3.connect(str(SQLITE_PATH))
    yield con
    con.close()

@pytest.fixture(scope="session")
def manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

@pytest.fixture(scope="session")
def diagnostics():
    return json.loads(DIAG_PATH.read_text(encoding="utf-8"))
