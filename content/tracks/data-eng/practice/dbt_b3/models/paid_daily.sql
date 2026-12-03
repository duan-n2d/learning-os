select substr(event_time,1,10) as day, sum(amount_cents) as paid_cents
from {{ ref('current_orders') }}
where not is_deleted and status = 'paid'
group by 1
