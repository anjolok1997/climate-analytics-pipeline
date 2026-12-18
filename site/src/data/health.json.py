"""Data health, for readers: each source's latest data year and file date, whether
this build passed its data tests, and the steps of the latest recorded Airflow run.
Every file a page loads is published with the site, so only each step's name, result
and plain cause label are exported: no logs, error text or run ids."""
import json
import os

from _lib import REPO, emit, one, rows

SOURCES = [
    ("OWID energy", "raw_energy", "select max(year) from stg_energy where renewables_share_pct is not null"),
    ("OWID CO₂ (Global Carbon Budget)", "raw_owid_co2", "select max(year) from stg_owid_co2 where co2_mt is not null"),
    ("World Bank WDI", "raw_worldbank", "select max(year) from stg_worldbank where gdp_ppp_const2021 is not null"),
    ("Ember yearly electricity", "raw_ember", "select max(year) from stg_ember where generation_twh is not null"),
    ("NASA GISS GISTEMP v4", "raw_gistemp", "select max(year) from stg_gistemp_annual"),
    ("NOAA CPC RONI", "raw_noaa_roni", "select max(year) from stg_noaa_roni"),
]
LAST_RUN_COLUMNS = ["pipeline", "step", "result", "cause_label"]
STEP_ORDER = ["extract_load", "quality_gate", "promote", "publish_staging"]


def last_airflow_run() -> list[dict]:
    """Steps of each DAG's latest Airflow run. Runs outside Airflow (dag_id 'local',
    e.g. the site build and its deliberate bad-data check) are not pipeline runs."""
    steps = rows("""
        with latest as (
            select dag_id, arg_max(run_id, started_at) as run_id
            from ops_run_triage where dag_id <> 'local' group by dag_id
        )
        select t.dag_id as pipeline, t.step,
               case t.status when 'success' then 'Worked' when 'skipped' then 'Skipped' else 'Failed' end as result,
               t.cause_label, t.started_at
        from ops_run_triage t join latest using (dag_id, run_id)
        qualify row_number() over (partition by t.dag_id, t.step order by t.try_number desc, t.started_at desc) = 1
    """)
    order = {s: i for i, s in enumerate(STEP_ORDER)}
    steps.sort(key=lambda r: (r["pipeline"], order.get(r["step"], len(order)), r["started_at"]))
    return [{k: r[k] for k in LAST_RUN_COLUMNS} for r in steps]


def main() -> None:
    sources = []
    for name, table, q in SOURCES:
        updated = rows(f"select max(_source_last_modified) as source_updated from {table}")[0]
        sources.append({"source": name, **updated, "latest_data_year": one(q)})

    target = os.environ.get("SITE_DBT_TARGET", str(REPO / "dbt" / "target"))
    rr = os.path.join(target, "run_results.json")
    statuses = []
    if os.path.exists(rr):
        with open(rr) as f:
            statuses = [r.get("status") for r in json.load(f).get("results", []) if r.get("unique_id", "").startswith("test.")]

    emit({"sources": sources, "checks_passed": bool(statuses) and not {"fail", "error"} & set(statuses),
          "last_run_steps": last_airflow_run()})


if __name__ == "__main__":
    main()
