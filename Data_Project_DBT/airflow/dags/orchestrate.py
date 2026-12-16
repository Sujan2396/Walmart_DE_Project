from airflow.sdk import dag, task
from airflow.operators.bash import BashOperator

@dag
def orchestrate():
    @task
    def ingest_cdc():
        return "ingestcdc task completed"
    @task.bash
    def source_freshness():
        #Manually set the working directory to the Walmart project before running dbt source freshness
        return "cd /opt/airflow/walmart_project && dbt source freshness"

    ingest_cdc() >> source_freshness()