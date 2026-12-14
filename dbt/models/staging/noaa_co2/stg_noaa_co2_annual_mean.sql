-- NOAA GML yearly mean CO₂ in the air at Mauna Loa (ppm). Latest year provisional.
with s as (
    select
        cast(year as integer)                              as year,
        cast(value_ppm as {{ dbt.type_float() }})          as co2_ppm,
        cast(uncertainty_ppm as {{ dbt.type_float() }})    as uncertainty_ppm,
        _loaded_at,
        _source_sha256
    from {{ source('raw', 'raw_noaa_co2') }}
    where series = 'mlo_annual_mean'
)
select
    year,
    co2_ppm,
    uncertainty_ppm,
    year = max(year) over ()                               as provisional,
    -- Mauna Loa was shut by the eruption: Dec 2022 to 4 Jul 2023 were measured at Maunakea.
    year in (2022, 2023)                                   as partly_measured_at_maunakea,
    _loaded_at,
    _source_sha256
from s
