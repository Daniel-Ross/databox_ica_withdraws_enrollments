from databox_connector.connect import (
    create_databox_dimensioned_records,
    create_databox_records,
    push_data,
)
import polars as pl
from sqlconnector.connector import create_connections
from datetime import datetime, timedelta

month_ago = datetime.today() - timedelta(days=31)
month_ago_str = month_ago.isoformat()
CONNECTIONS = create_connections()
staging_engine = CONNECTIONS["staging"]

with staging_engine.begin() as conn:
    withdraws_by_status_query = f"""
    select exitdate,
    status,
    count
    from dbo.hldata_ica_withdraws_enrollments_status
    where recorded_date >= '{month_ago_str}'
    """
    withdraws_by_status = pl.read_database(connection=conn, query=withdraws_by_status_query)
    withdraws_by_status = withdraws_by_status.with_columns(
        exitdate=pl.col("exitdate").dt.to_string()
    )
    withdraws_by_status_records = withdraws_by_status.to_dicts()
    withdraws_by_status_entries = create_databox_dimensioned_records(
        records=withdraws_by_status_records,
        metric_name="ica_withdraws_enrollments_status",
        dim_type="status",
        count_column="count",
        date_column="exitdate",
    )

    data_to_push = {"withdraws_enrollments_status": withdraws_by_status_entries}
    for name, frame in data_to_push.items():
        print(f"Pushing {name}")
        push_data(frame)
    print("Done")
