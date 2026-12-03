{% snapshot customer_history %}
{{ config(target_schema='snapshots', unique_key='customer_id', strategy='check', check_cols=['region']) }}
select customer_id, region from {{ ref('raw_customers') }}
{% endsnapshot %}
