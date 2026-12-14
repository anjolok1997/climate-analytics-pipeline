{#
  Model-level test: the flag column (provisional / preliminary) must be true for the
  latest year and false for every other year, within each partition if given. Fails
  for every row where that isn't so, so new data can't arrive unflagged.
#}
{% test only_latest_year_flagged(model, flag_column, year_column='year', partition_by=none) %}
with t as (
    select
        {{ year_column }} as y,
        {{ flag_column }} as flagged,
        max({{ year_column }}) over ({% if partition_by %}partition by {{ partition_by }}{% endif %}) as latest
    from {{ model }}
)
select *
from t
where flagged is null
   or (y = latest and not flagged)
   or (y <> latest and flagged)
{% endtest %}
