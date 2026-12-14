{#
  Fails for rows where the column is not strictly greater than `threshold`
  (for example an uncertainty, which must be positive). Nulls pass.
#}
{% test value_greater_than(model, column_name, threshold=0) %}
select *
from {{ model }}
where {{ column_name }} is not null
  and {{ column_name }} <= {{ threshold }}
{% endtest %}
