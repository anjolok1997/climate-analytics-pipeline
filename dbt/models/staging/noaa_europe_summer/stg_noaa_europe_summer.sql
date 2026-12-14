-- NOAA NCEI Climate at a Glance: Europe, land only, June-August mean temperature, °C
-- above NOAA's 1901-2000 average. Not the site's 1880-1900 baseline: never on one axis
-- with the world series. The latest year is preliminary.
with s as (
    select
        cast(year as integer)                              as year,
        cast(anomaly_c as {{ dbt.type_float() }})          as anomaly_vs_1901_2000_c,
        base_period,
        _loaded_at,
        _source_sha256
    from {{ source('raw', 'raw_noaa_europe_summer') }}
)
select
    year,
    anomaly_vs_1901_2000_c,
    base_period,
    year = max(year) over ()                               as preliminary,
    _loaded_at,
    _source_sha256
from s
