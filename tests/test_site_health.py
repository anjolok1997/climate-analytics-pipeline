"""Data health page: the last-run table exports only step, result and cause label,
and the site build fails if its source view lacks those columns."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import duckdb
import pytest

DATA = Path(__file__).resolve().parents[1] / "site" / "src" / "data"
COLUMNS = ("run_id varchar, dag_id varchar, step varchar, try_number int, "
           "started_at timestamp, status varchar, cause_label varchar, error_excerpt varchar")


def _loader(db: Path, monkeypatch):
    monkeypatch.setenv("SITE_DUCKDB", str(db))
    monkeypatch.syspath_prepend(str(DATA))
    sys.modules.pop("_lib", None)
    spec = importlib.util.spec_from_file_location("health_loader", DATA / "health.json.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _warehouse(tmp_path: Path, columns: str, rows: list[tuple]) -> Path:
    db = tmp_path / "w.duckdb"
    c = duckdb.connect(str(db))
    c.execute(f"create table ops_run_triage ({columns})")
    if rows:
        c.executemany(f"insert into ops_run_triage values ({', '.join('?' * len(rows[0]))})", rows)
    c.close()
    return db


def test_last_run_shows_latest_airflow_run_only(tmp_path, monkeypatch):
    db = _warehouse(tmp_path, COLUMNS, [
        ("old", "owid_co2", "extract_load", 1, "2026-12-01 10:00", "failed", "Source could not be downloaded", "host x"),
        ("new", "owid_co2", "quality_gate", 1, "2026-12-08 10:05", "failed", "New data failed a data check", "log"),
        ("new", "owid_co2", "extract_load", 1, "2026-12-08 10:00", "success", "Worked", None),
        ("local-1", "local", "quality_gate", 1, "2026-12-09 10:00", "failed", "New data failed a data check", "demo"),
    ])
    assert _loader(db, monkeypatch).last_airflow_run() == [
        {"pipeline": "owid_co2", "step": "extract_load", "result": "Worked", "cause_label": "Worked"},
        {"pipeline": "owid_co2", "step": "quality_gate", "result": "Failed", "cause_label": "New data failed a data check"},
    ]


def test_no_airflow_run_gives_empty_table(tmp_path, monkeypatch):
    db = _warehouse(tmp_path, COLUMNS, [
        ("local-1", "local", "dbt_build", 1, "2026-12-09 10:00", "success", "Worked", None)])
    assert _loader(db, monkeypatch).last_airflow_run() == []


def test_missing_column_fails_the_build(tmp_path, monkeypatch):
    db = _warehouse(tmp_path, COLUMNS.replace(", cause_label varchar", ""), [])
    with pytest.raises(duckdb.BinderException, match="cause_label"):
        _loader(db, monkeypatch).last_airflow_run()
