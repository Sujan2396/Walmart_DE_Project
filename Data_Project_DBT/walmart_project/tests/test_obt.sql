{{ config(severity='warn') }}

select *
from {{ ref('obt_b') }}
where orders_order_id is null
   or orders_customer_id is null
   or orders_store_id is null
   or order_items_product_id is null
   or order_items_order_item_id is null
