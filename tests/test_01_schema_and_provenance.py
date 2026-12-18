"""Schema, row count, database parity, and SHA-256 provenance tests (120 tests)."""
import hashlib
import json
from pathlib import Path
import pytest
from conftest import BASE_DIR, DUCKDB_PATH, SQLITE_PATH, EXPECTED_TABLES

REQ_COLS = {"record_id", "data_origin", "synthetic_flag", "created_at", "schema_version", "provenance_status"}

def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def test_manifest_counts_and_db_hashes(manifest):
    assert manifest["dataset_count"] == 29
    assert manifest["total_rows"] == 6782
    assert len(manifest["files"]) == 87
    assert _sha256(DUCKDB_PATH) == manifest["duckdb_sha256"]
    assert _sha256(SQLITE_PATH) == manifest["sqlite_sha256"]

@pytest.mark.parametrize("table,expected_rows", list(EXPECTED_TABLES.items()))
def test_duckdb_row_count(duck_con, table, expected_rows):
    cnt = duck_con.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
    assert cnt == expected_rows

@pytest.mark.parametrize("table,expected_rows", list(EXPECTED_TABLES.items()))
def test_sqlite_row_count(sqlite_con, table, expected_rows):
    cnt = sqlite_con.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
    assert cnt == expected_rows

@pytest.mark.parametrize("table", list(EXPECTED_TABLES.keys()))
def test_required_provenance_columns_and_unique_pk(duck_con, table):
    cols = {r[0] for r in duck_con.execute(f'DESCRIBE "{table}"').fetchall()}
    assert REQ_COLS.issubset(cols)
    total = duck_con.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
    uniq = duck_con.execute(f'SELECT COUNT(DISTINCT record_id) FROM "{table}"').fetchone()[0]
    assert uniq == total

@pytest.mark.parametrize("table", list(EXPECTED_TABLES.keys()))
def test_json_schema_exists_and_valid(table):
    p = BASE_DIR / f"data/schemas/{table}.schema.json"
    assert p.exists()
    obj = json.loads(p.read_text(encoding="utf-8"))
    assert obj["title"] == table
    assert REQ_COLS.issubset(set(obj["required"]))

def test_knowledge_graph_schema_alignment():
    p = BASE_DIR / "data/schemas/knowledge_graph_schema.json"
    kg = json.loads(p.read_text(encoding="utf-8"))
    assert "HAS_FPIC_STATUS" in kg["edge_types"]
    assert "HAS_BENEFIT_SHARING" in kg["edge_types"]
    assert "HAS_GRIEVANCE_CHANNEL" in kg["edge_types"]
    assert "ALIGNED_WITH_AGENT" in kg["edge_types"]

def test_csv_parquet_sha256_spot_all(manifest):
    for entry in manifest["files"]:
        p = BASE_DIR / entry["path"]
        assert p.exists(), f"Missing {p}"
        assert _sha256(p) == entry["sha256"], f"Hash mismatch for {p}"
