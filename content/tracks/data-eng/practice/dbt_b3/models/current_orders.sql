{{ config(materialized='incremental', unique_key='order_id', incremental_strategy='delete+insert') }}
with ranked as (
  select *, row_number() over(partition by order_id order by source_seq desc) as rn
  from {{ ref('raw_changes') }}
  {% if is_incremental() %}
  where source_seq >= coalesce((select max(source_seq) from {{ this }}), 0)
  {% endif %}
)
select order_id,
  case when op = 'd' then null else customer_id end as customer_id,
  case when op = 'd' then null else event_time end as event_time,
  case when op = 'd' then null else amount_cents end as amount_cents,
  case when op = 'd' then null else status end as status,
  source_seq, op = 'd' as is_deleted
from ranked where rn = 1
