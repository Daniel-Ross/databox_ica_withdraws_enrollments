import polars as pl
from sqlconnector.connector import create_connections
from sqlalchemy.exc import IntegrityError
from datetime import datetime
from genius_sftp import retrieve_file_data

today_str = datetime.today().date().isoformat()

CONNECTIONS = create_connections()

staging_engine = CONNECTIONS["staging"]


def main():
    files = {"enrollment_exits.csv": "enrollment_exits"}
    data = retrieve_file_data(files)
    enrollments = data["enrollment_exits"]
    # enrollments = pl.read_excel("data_in/enrollment_withdraws.xlsx")
    enrollments.columns = [col.lower() for col in enrollments.columns]
    enrollments = enrollments.with_columns(
        # startdate=pl.col("startdate").dt.date(), exitdate=pl.col("exitdate").dt.date(),
        startdate=pl.col("startdate").str.to_datetime("%m/%d/%Y %I:%M:%S %p").dt.date(),
        exitdate=pl.col("exitdate").str.to_datetime("%m/%d/%Y %I:%M:%S %p").dt.date(),
    )
    withdraws_by_date_by_status = enrollments.group_by(["exitdate", "status"]).agg(
        pl.col("studentindex").count().alias("count")
    )
    withdraws_by_date_by_status = withdraws_by_date_by_status.with_columns(
        db_key=pl.concat_str(pl.col("exitdate"), pl.col("status")),
        recorded_date=pl.lit(today_str),
        exitdate=pl.col("exitdate").dt.to_string(),
    )
    with staging_engine.begin() as conn:
        try:
            withdraws_by_date_by_status.write_database(
                connection=conn,
                table_name="dbo.hldata_ica_enrollments_exits_status",
                if_table_exists="append",
            )
        except IntegrityError:
            print("Integrity problem. Do one or more records already exist?")
    print("Done")


if __name__ == "__main__":
    main()
