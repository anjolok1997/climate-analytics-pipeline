{#
  Model-level test: one row per year with no gaps between the first and the last year,
  within each partition if given. Returns one row per partition that has gaps or
  duplicate years.
#}
{% test no_missing_years(model, year_column='year', partition_by=none) %}
select
    {% if partition_by %}{{ partition_by }},{% endif %}
    min({{ year_column }}) as first_year,
    max({{ year_column }}) as last_year,
    count(*) as n_rows
from {{ model }}
{% if partition_by %}group by {{ partition_by }}{% endif %}
having count(*) <> max({{ year_column }}) - min({{ year_column }}) + 1
    or count(distinct {{ year_column }}) <> count(*)
{% endtest %}
