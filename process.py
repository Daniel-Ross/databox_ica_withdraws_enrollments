import polars as pl
from sqlconnector.connector import create_connections
from sqlalchemy.exc import IntegrityError

CONNECTIONS = create_connections()
WITHDRAW_STATUSES = ["WITHDRAWN", "WITHDRAWN_OWES_PAYMENT", "WITHDRAWN_GRACE"]

staging_engine = CONNECTIONS["staging"]


def main():
    # TODO: The students file name will be different than 2024_students.xlsx
    students = pl.read_excel("data_in/2024_students.xlsx")
    students.columns = [col.lower() for col in students.columns]
    students = students.with_columns(datewithdrew=pl.col("datewithdrew").dt.date())

    withdraws_by_status_grade = students.group_by(["datewithdrew", "status", "gradelevel"]).agg(
        pl.col("studentindex").count().alias("count")
    )
    withdraws_by_status_grade.columns = [col.lower() for col in withdraws_by_status_grade.columns]
    withdraws_by_status_grade = withdraws_by_status_grade.with_columns(
        db_key=pl.concat_str(
            [
                pl.col("datewithdrew").dt.to_string(),
                pl.col("status"),
                pl.col("gradelevel").cast(pl.String),
            ],
            separator="-",
        )
    )

    with staging_engine.begin() as conn:
        try:
            withdraws_by_status_grade.write_database(
                connection=conn,
                table_name="dbo.hldata_ica_withdraws_students",
                if_table_exists="append",
            )
        except IntegrityError:
            print("Integrity problem. Do one or more records already exist?")
    print("Done")


if __name__ == "__main__":
    main()
