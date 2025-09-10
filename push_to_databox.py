from databox_connector.connect import (
    create_databox_dimensioned_records,
    create_databox_records,
    push_data,
)
import polars as pl
from sqlconnector.connector import create_connections

CONNECTIONS = create_connections()
staging_engine = CONNECTIONS["staging"]

with staging_engine.begin() as conn:
    withdraws_by_status_query = """
    select exitdate,
    status,
    count
    from dbo.hldata_ica_withdraws_enrollments_status
    """
    withdraws_by_status = pl.read_database(connection=conn, query=withdraws_by_status_query)
    # total_withdraws_records = dict(total_withdraws.iter_rows())
    # total_withdraws_entries = create_databox_records(
    #     databox_dict=total_withdraws_records, metric_name="ica_withdraws_students_all"
    # )
    # data_to_push = {"withdraws_students_all": total_withdraws_entries}
    # for name, frame in data_to_push.items():
    #     print(f"Pushing {name}")
    #     push_data(frame)
    print("Done")
