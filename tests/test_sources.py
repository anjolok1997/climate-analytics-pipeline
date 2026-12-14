"""OWID CO₂ and World Bank source modules, on the real-data samples."""
from __future__ import annotations

from pathlib import Path

import ember
import gistemp
import load_sources
import noaa_co2
import noaa_europe_summer
import noaa_roni
import owid_co2
import pandas as pd
import pytest
import worldbank
from sqlalchemy import create_engine, text

import common

FIX = Path(__file__).parent / "fixtures"


def test_owid_co2_read_keeps_curated_columns():
    df = owid_co2.read(str(FIX / "owid_co2_sample.csv"))[owid_co2.RAW_TABLE]
    assert list(df.columns) == owid_co2.COLUMNS
    assert "Kosovo" in set(df.country)  # no ISO code in OWID; dbt maps it to XKX


def test_worldbank_read_and_aggregate_flag():
    df = worldbank.read(str(FIX / "worldbank_sample.csv"))[worldbank.RAW_TABLE]
    assert list(df.columns) == worldbank.COLUMNS
    assert set(df.loc[df.is_aggregate, "iso3"]) == {"WLD", "EUU"}
    assert "XKX" in set(df.iso3)


def test_ember_read_keeps_countries_world_and_totals():
    df = ember.read(str(FIX / "ember_sample.csv"))[ember.RAW_TABLE]
    assert set(df.electricity_source) == set(ember.KEEP_SOURCES)  # "Solar" rows dropped
    assert "World" in set(df.area)
    assert {"XKX", "TWN"} <= set(df.iso3.dropna())


def test_gistemp_read_parses_title_line_and_missing_values():
    df = gistemp.read(str(FIX / "gistemp_glb.csv"))[gistemp.RAW_TABLE]
    jd = df[df.period == "J-D"].set_index("year").anomaly_c
    assert jd.index.min() == 1880
    assert 2026 not in jd.index  # incomplete year ("***") is dropped, not zero
    assert set(df.base_period) == {"1951-1980"}


def test_noaa_roni_read():
    df = noaa_roni.read(str(FIX / "noaa_roni.txt"))[noaa_roni.RAW_TABLE]
    assert df.season_index.between(1, 12).all()
    assert df.year.min() == 1950


def _land_co2(tmp_path, monkeypatch, folder):
    monkeypatch.setattr(common, "DEFAULT_RAW_DIR", tmp_path / "raw")
    return noaa_co2.land(str(folder)).path


def test_noaa_co2_read(tmp_path, monkeypatch):
    df = noaa_co2.read(_land_co2(tmp_path, monkeypatch, FIX / "noaa_co2"))[noaa_co2.RAW_TABLE]
    assert set(df.series) == {"mlo_growth", "global_growth", "mlo_annual_mean"}
    assert not df.duplicated(["series", "year"]).any()
    by = {s: g.set_index("year") for s, g in df.groupby("series")}
    assert by["mlo_growth"].index.min() == 1959 and by["global_growth"].index.min() == 1959
    assert by["mlo_annual_mean"].index.min() == 1959
    assert by["mlo_annual_mean"].loc[2025, "value_ppm"] == 427.35
    assert (df.uncertainty_ppm > 0).all()


def test_noaa_co2_rejects_a_web_page(tmp_path, monkeypatch):
    folder = tmp_path / "files"
    folder.mkdir()
    for name, _ in noaa_co2.FILES.values():
        (folder / name).write_text((FIX / "noaa_co2" / name).read_text())
    (folder / "co2_gr_gl.txt").write_text("<!DOCTYPE html><html>Not Found</html>")
    with pytest.raises(common.SchemaDriftError, match="co2_gr_gl.txt"):
        _land_co2(tmp_path, monkeypatch, folder)


def test_noaa_co2_schema_drift(tmp_path, monkeypatch):
    landed = Path(_land_co2(tmp_path, monkeypatch, FIX / "noaa_co2"))
    text_ = landed.read_text()
    renamed = tmp_path / "renamed.txt"
    renamed.write_text(text_.replace("# year     mean      unc", "# year     mean      sd"))
    with pytest.raises(common.SchemaDriftError, match="co2_annmean_mlo.txt"):
        noaa_co2.read(str(renamed))
    missing = tmp_path / "missing.txt"
    missing.write_text(text_.split(noaa_co2.MARKER + "co2_annmean_mlo.txt")[0])
    with pytest.raises(common.SchemaDriftError, match="missing"):
        noaa_co2.read(str(missing))
    extra = tmp_path / "extra.txt"
    extra.write_text(text_.replace("2025   427.35", "2025   427.35   9.99", 1))
    with pytest.raises(common.SchemaDriftError, match="unexpected data line"):
        noaa_co2.read(str(extra))


def test_noaa_europe_summer_read():
    df = noaa_europe_summer.read(str(FIX / "noaa_europe_summer.csv"))[noaa_europe_summer.RAW_TABLE]
    assert list(df.columns) == ["year", "anomaly_c", "base_period"]
    assert df.year.is_unique and df.year.min() == 1950
    assert list(df.year) == list(range(1950, df.year.max() + 1))
    assert set(df.base_period) == {"1901-2000"}
    assert df.anomaly_c.notna().all()


def test_noaa_europe_summer_rejects_a_web_page_or_other_series(tmp_path):
    page = tmp_path / "page.csv"
    page.write_text("<!DOCTYPE html>\n<html><title>404</title></html>\n")
    with pytest.raises(common.SchemaDriftError, match="first line"):
        noaa_europe_summer.read(str(page))
    other = tmp_path / "other.csv"
    other.write_text((FIX / "noaa_europe_summer.csv").read_text().replace("June - August", "January - March", 1))
    with pytest.raises(common.SchemaDriftError, match="first line"):
        noaa_europe_summer.read(str(other))
    rebased = tmp_path / "rebased.csv"
    rebased.write_text((FIX / "noaa_europe_summer.csv").read_text().replace("1901-2000", "1991-2020", 1))
    with pytest.raises(common.SchemaDriftError, match="Base Period"):
        noaa_europe_summer.read(str(rebased))


class _HttpResp:
    def __init__(self, status, body):
        self.status_code, self.text = status, body

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


def test_noaa_europe_summer_steps_back_a_year_until_the_summer_is_published(tmp_path, monkeypatch):
    csv_text = (FIX / "noaa_europe_summer.csv").read_text()
    asked = []

    class Session:
        def get(self, url, timeout=None):
            asked.append(url)
            if "1950-2027" in url:  # NOAA answers a future end year with a 404 web page
                return _HttpResp(404, "<!DOCTYPE html><html>Not found</html>")
            return _HttpResp(200, csv_text)

    monkeypatch.setattr(common, "DEFAULT_RAW_DIR", tmp_path / "raw")
    monkeypatch.setattr(common, "make_session", lambda: Session())
    monkeypatch.delenv("ALLOW_STALE_SOURCES", raising=False)
    landed = noaa_europe_summer.land(today=__import__("datetime").date(2027, 3, 1))
    assert asked == [noaa_europe_summer.url_for(2027), noaa_europe_summer.url_for(2026)]
    assert landed.url == noaa_europe_summer.url_for(2026)
    assert noaa_europe_summer.is_series_csv(Path(landed.path).read_text())


def test_noaa_europe_summer_never_lands_a_web_page(tmp_path, monkeypatch):
    class Session:
        def get(self, url, timeout=None):
            return _HttpResp(200, "<!DOCTYPE html><html>maintenance</html>")

    monkeypatch.setattr(common, "DEFAULT_RAW_DIR", tmp_path / "raw")
    monkeypatch.setattr(common, "make_session", lambda: Session())
    monkeypatch.delenv("ALLOW_STALE_SOURCES", raising=False)
    with pytest.raises(common.SchemaDriftError, match="no CSV"):
        noaa_europe_summer.land()
    assert not (tmp_path / "raw" / "noaa_europe_summer" / noaa_europe_summer.FILENAME).exists()


def test_owid_co2_schema_drift(tmp_path):
    bad = tmp_path / "co2.csv"
    pd.read_csv(FIX / "owid_co2_sample.csv").rename(columns={"consumption_co2": "cons"}).to_csv(bad, index=False)
    with pytest.raises(common.SchemaDriftError, match="consumption_co2"):
        owid_co2.read(str(bad))


class _Resp:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self.payload


class _Session:
    def get(self, url, timeout=None):
        if "/country?" in url:
            return _Resp([{"pages": 1}, [
                {"id": "FRA", "name": "France", "region": {"value": "Europe & Central Asia"},
                 "incomeLevel": {"value": "High income"}},
                {"id": "WLD", "name": "World", "region": {"value": "Aggregates"},
                 "incomeLevel": {"value": "Aggregates"}},
            ]])
        value = 68e6 if "SP.POP.TOTL" in url else 3.5e12
        return _Resp([{"pages": 1, "lastupdated": "2026-11-11"}, [
            {"countryiso3code": "FRA", "date": "2024", "value": value},
            {"countryiso3code": "WLD", "date": "2024", "value": value * 100},
        ]])


def test_worldbank_build_csv_is_tidy_and_sorted(tmp_path):
    out = tmp_path / "wb.csv"
    worldbank.build_csv(str(out), session=_Session())
    df = pd.read_csv(out)
    assert list(df.columns) == worldbank.COLUMNS
    assert df.loc[df.iso3 == "FRA", "gdp_ppp_const2021"].item() == 3.5e12
    assert bool(df.loc[df.iso3 == "WLD", "is_aggregate"].item()) is True


def test_load_all_sources_from_samples(tmp_path, monkeypatch):
    monkeypatch.setenv("WAREHOUSE_URL", f"duckdb:///{tmp_path / 'w.duckdb'}")
    monkeypatch.setattr(common, "DEFAULT_RAW_DIR", tmp_path / "raw")
    monkeypatch.setenv("OWID_ENERGY_FILE", str(FIX / "owid_energy_sample.csv"))
    monkeypatch.setenv("OWID_CO2_FILE", str(FIX / "owid_co2_sample.csv"))
    monkeypatch.setenv("WORLDBANK_FILE", str(FIX / "worldbank_sample.csv"))
    monkeypatch.setenv("EMBER_FILE", str(FIX / "ember_sample.csv"))
    monkeypatch.setenv("GISTEMP_FILE", str(FIX / "gistemp_glb.csv"))
    monkeypatch.setenv("NOAA_RONI_FILE", str(FIX / "noaa_roni.txt"))
    monkeypatch.setenv("NOAA_CO2_DIR", str(FIX / "noaa_co2"))
    monkeypatch.setenv("NOAA_EUROPE_SUMMER_FILE", str(FIX / "noaa_europe_summer.csv"))
    assert load_sources.main([]) == 0
    engine = create_engine(f"duckdb:///{tmp_path / 'w.duckdb'}")
    with engine.connect() as conn:
        for table in ("raw_energy", "raw_owid_co2", "raw_worldbank", "raw_ember", "raw_gistemp", "raw_noaa_roni", "raw_noaa_co2",
                      "raw_noaa_europe_summer", "ops_run_steps", "ops_dbt_results"):
            conn.execute(text(f"select count(*) from {table}")).scalar()
