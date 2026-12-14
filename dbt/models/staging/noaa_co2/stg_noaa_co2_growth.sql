-- NOAA GML yearly rise in CO₂ in the air (ppm per year, Jan 1 to Dec 31), Mauna Loa and
-- global. This is CO₂ building up in the air, not CO₂ emitted by countries.
-- The latest year of each series is provisional (NOAA: "subject to change").
with s as (
    select
        case series when 'mlo_growth' then 'mauna_loa' when 'global_growth' then 'global' end as series,
        cast(year as integer)                              as year,
        cast(value_ppm as {{ dbt.type_float() }})          as growth_ppm,
        cast(uncertainty_ppm as {{ dbt.type_float() }})    as uncertainty_ppm,
        _loaded_at,
        _source_sha256
    from {{ source('raw', 'raw_noaa_co2') }}
    where series in ('mlo_growth', 'global_growth')
)
select
    series || '-' || cast(year as varchar)                 as growth_key,
    series,
    year,
    growth_ppm,
    uncertainty_ppm,
    year = max(year) over (partition by series)            as provisional,
    -- Mauna Loa was shut by the eruption: Dec 2022 to 4 Jul 2023 were measured at Maunakea.
    (series = 'mauna_loa' and year in (2022, 2023))        as partly_measured_at_maunakea,
    _loaded_at,
    _source_sha256
from s
