"""Rules introduced with data version 1.1.0 (see CHANGELOG.md)."""
import pandas as pd
import pyarrow.parquet as pq
import pytest
from conftest import BASE_DIR, EXPECTED_TABLES


def load(name):
    return pd.read_csv(BASE_DIR / f"data/synthetic/csv/{name}.csv", keep_default_na=False)


@pytest.mark.parametrize("table", list(EXPECTED_TABLES))
def test_csv_parquet_and_databases_hold_the_same_values(duck_con, sqlite_con, table):
    csv = load(table)
    parquet = pq.read_table(BASE_DIR / f"data/synthetic/parquet/{table}.parquet").to_pandas()
    duck = duck_con.execute(f'SELECT * FROM "{table}"').fetchall()
    lite = sqlite_con.execute(f'SELECT * FROM "{table}"').fetchall()
    rows = [tuple(map(str, r)) for r in csv.itertuples(index=False)]
    assert [tuple(map(str, r)) for r in parquet.itertuples(index=False)] == rows
    assert [tuple(map(str, r)) for r in duck] == rows
    assert [tuple(str(bool(v)) if csv[c].dtype == bool else str(v) for c, v in zip(csv.columns, r)) for r in lite] == rows


def test_manifest_data_version(manifest):
    assert manifest["data_version"] == "1.1.0"


def test_ph_lies_in_the_band_of_the_soil_category():
    d = load("soil_health_profiles").merge(load("agricultural_soil_categories")[["soil_category_id", "typical_ph_band"]], on="soil_category_id")
    low = d.typical_ph_band.str.extract(r"^([\d.]+)-")[0].astype(float)
    high = d.typical_ph_band.str.extract(r"-([\d.]+)_")[0].astype(float)
    assert len(d) == 300 and ((d.ph_value >= low) & (d.ph_value <= high)).all()


def test_no_compost_from_rejected_biomass():
    d = load("compost_production_scenarios").merge(load("organic_biomass_resource_scenarios")[["biomass_scenario_id", "contamination_screening_status"]], on="biomass_scenario_id")
    assert len(d) == 250 and not (d.contamination_screening_status == "REJECTED_CONTAMINATED").any()


def test_price_above_cost():
    d = load("organic_amendment_product_scenarios")
    assert (d.unit_price_idr_per_kg > d.unit_cost_idr_per_kg).all()


def test_adat_tenure_only_in_adat_villages():
    adat = load("rural_communities").set_index("community_id").adat_community_flag
    d = load("aggregate_producer_segments")
    assert d[d.tenure_type == "ADAT_COMMUNAL"].community_id.map(adat).all()


def test_engineering_review_for_terraces_gullies_and_slumps():
    d = load("erosion_land_degradation_scenarios")
    need = (d.measure_type == "engineered_terrace") | d.erosion_type.isin(["gully", "slope_slump"])
    assert (d.qualified_engineering_review_required == need).all()


def test_no_verified_label_on_placeholder_evidence():
    assert not (load("evidence_records").confidence_band == "high_verified_only").any()
