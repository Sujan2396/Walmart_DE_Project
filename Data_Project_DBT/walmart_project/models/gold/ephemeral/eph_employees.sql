-- Built from silver, not obt_b: orders record a store, not an employee.
select
    employee_id as employees_employee_id,
    first_name as employees_first_name,
    last_name as employees_last_name,
    email as employees_email,
    job_title as employees_job_title,
    salary as employees_salary,
    store_id as employees_store_id,
    created_timestamp as employees_created_timestamp,
    updated_timestamp as employees_updated_timestamp,
    is_active as employees_is_active,
    processed_at as employees_processed_at,
    current_timestamp() as employees_gold_processed_at
from
    {{ ref('employees_t') }}
