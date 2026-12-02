import argparse
from urllib import error, parse, request
from uuid import uuid4

from pyspark.sql import SparkSession
from pyspark.sql.types import DecimalType, DoubleType, IntegerType, LongType, StringType

from reports import REPORTS


PG_URL = "jdbc:postgresql://postgres:5432/lab2"
PG_PROPERTIES = {"user": "lab", "password": "lab", "driver": "org.postgresql.Driver"}
CH_URL = "http://clickhouse:8123/"

STAR_QUERIES = {
    "dim_customer": """
        SELECT DISTINCT customer_email, customer_first_name, customer_last_name,
               customer_age, customer_country, customer_postal_code,
               customer_pet_type, customer_pet_name, customer_pet_breed
        FROM mock_data
    """,
    "dim_seller": """
        SELECT DISTINCT seller_email, seller_first_name, seller_last_name,
               seller_country, seller_postal_code
        FROM mock_data
    """,
    "dim_product": """
        SELECT DISTINCT source_file, sale_product_id, product_name, product_category,
               product_price, product_quantity, pet_category, product_weight, product_color,
               product_size, product_brand, product_material, product_description,
               product_rating, product_reviews, product_release_date, product_expiry_date
        FROM mock_data
    """,
    "dim_store": """
        SELECT DISTINCT store_email, store_name, store_location, store_city,
               store_state, store_country, store_phone
        FROM mock_data
    """,
    "dim_supplier": """
        SELECT DISTINCT supplier_email, supplier_name, supplier_contact, supplier_phone,
               supplier_address, supplier_city, supplier_country
        FROM mock_data
    """,
    "dim_date": """
        SELECT DISTINCT sale_date, year(sale_date) AS year, month(sale_date) AS month
        FROM mock_data
    """,
    "fact_sales": """
        SELECT source_file, id, sale_date, customer_email, seller_email, sale_product_id,
               store_email, supplier_email, sale_quantity, sale_total_price
        FROM mock_data
    """,
}


def read_postgres(spark, table):
    return spark.read.jdbc(PG_URL, table, properties=PG_PROPERTIES)


def build_star(spark):
    read_postgres(spark, "public.mock_data").createOrReplaceTempView("mock_data")
    # Spark готовит таблицы в staging. Готовая звезда обновляется одной транзакцией.
    jvm = spark.sparkContext._jvm
    jvm.java.lang.Class.forName(PG_PROPERTIES["driver"])
    connection = jvm.java.sql.DriverManager.getConnection(
        PG_URL, PG_PROPERTIES["user"], PG_PROPERTIES["password"]
    )
    statement = connection.createStatement()
    try:
        statement.execute("SELECT pg_advisory_lock(2)")
        for table, query in STAR_QUERIES.items():
            spark.sql(query).coalesce(2).write.jdbc(
                PG_URL, f"staging.{table}", mode="overwrite", properties=PG_PROPERTIES
            )

        connection.setAutoCommit(False)
        statement.execute("TRUNCATE " + ", ".join(f"star.{table}" for table in STAR_QUERIES))
        for table in STAR_QUERIES:
            count = statement.executeUpdate(f"INSERT INTO star.{table} SELECT * FROM staging.{table}")
            statement.execute(f"DROP TABLE staging.{table}")
            print(f"star.{table}: {count}")
        connection.commit()
    finally:
        statement.close()
        connection.close()


def clickhouse(query, data=b""):
    params = parse.urlencode({"database": "lab2", "query": query, "wait_end_of_query": 1})
    req = request.Request(
        CH_URL + "?" + params,
        data=data,
        headers={"X-ClickHouse-User": "lab", "X-ClickHouse-Key": "lab"},
    )
    try:
        with request.urlopen(req, timeout=60) as response:
            return response.read()
    except error.HTTPError as exc:
        raise RuntimeError(exc.read().decode()) from exc


def clickhouse_type(data_type):
    if isinstance(data_type, DecimalType):
        return f"Decimal({data_type.precision}, {data_type.scale})"
    return {
        StringType: "String",
        IntegerType: "Int32",
        LongType: "Int64",
        DoubleType: "Float64",
    }[type(data_type)]


def clickhouse_column(field):
    data_type = clickhouse_type(field.dataType)
    if field.nullable:
        data_type = f"Nullable({data_type})"
    return f"{field.name} {data_type}"


def build_reports(spark):
    for table in STAR_QUERIES:
        if table != "dim_seller":
            read_postgres(spark, f"star.{table}").createOrReplaceTempView(table)

    for table, query in REPORTS.items():
        report = spark.sql(query)
        columns = ", ".join(clickhouse_column(field) for field in report.schema)
        rows = report.toJSON().collect()
        pending = f"{table}_{uuid4().hex}"
        clickhouse(f"CREATE TABLE {pending} ({columns}) ENGINE = MergeTree ORDER BY tuple()")
        try:
            if rows:
                clickhouse(f"INSERT INTO {pending} FORMAT JSONEachRow", "\n".join(rows).encode("utf-8"))
            clickhouse(f"CREATE TABLE IF NOT EXISTS {table} AS {pending}")
            clickhouse(f"EXCHANGE TABLES {table} AND {pending}")
        finally:
            clickhouse(f"DROP TABLE {pending}")
        print(f"lab2.{table}: {len(rows)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("job", choices=["star", "reports"])
    args = parser.parse_args()
    spark = SparkSession.builder.appName(f"lab2-{args.job}").config("spark.sql.shuffle.partitions", "4").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    try:
        if args.job == "star":
            build_star(spark)
        else:
            build_reports(spark)
    finally:
        spark.stop()
