from pyspark import pipelines as dp
from pyspark.sql.functions import (
    col, trim, lower, expr,
    year, month, when, lit
)
import re


@dp.table(name="bronze_candidates")
def bronze_candidates():
    df = (
        spark.readStream
        .format("cloudFiles")
        .option("cloudFiles.format", "csv")
        .option("header", "true")
        .option("delimiter", spark.conf.get("candidates.delimiter", ","))
        .load("/Volumes/workspace/default/raw_candidates/")
    )
    columns = [
        re.sub(r"[^a-zA-Z0-9_]+", "_", c.strip()).lower()
        for c in df.columns
    ]
    return df.toDF(*columns)


@dp.materialized_view(name="silver_candidates")
@dp.expect_all({
    "valid_email": "email IS NOT NULL AND email LIKE '%@%'",
    "valid_date": "application_date IS NOT NULL",
    "valid_experience": "yoe >= 0",
    "valid_code_score": "code_challenge_score IS NOT NULL",
    "valid_interview_score": "technical_interview_score IS NOT NULL",
    "no_rescued_data": "_rescued_data IS NULL"
})
def silver_candidates():
    df = spark.read.table("workspace.default.bronze_candidates")
    df = df.dropDuplicates()
    df = (
        df
        .withColumn("first_name", trim(col("first_name")))
        .withColumn("last_name", trim(col("last_name")))
        .withColumn("email", lower(trim(col("email"))))
        .withColumn("country", trim(col("country")))
        .withColumn("seniority", trim(col("seniority")))
        .withColumn("technology", trim(col("technology")))
        .withColumn("application_date", expr("try_cast(application_date AS DATE)"))
        .withColumn("yoe", expr("try_cast(yoe AS INT)"))
        .withColumn("code_challenge_score", expr("try_cast(code_challenge_score AS DOUBLE)"))
        .withColumn("technical_interview_score", expr("try_cast(technical_interview_score AS DOUBLE)"))
    )
    return df


@dp.materialized_view(name="gold_candidates")
def gold_candidates():
    df = spark.read.table("workspace.default.silver_candidates")
    df = (
        df
        .withColumn("application_year", year(col("application_date")))
        .withColumn("application_month", month(col("application_date")))
        .withColumn(
            "hired",
            when(
                col("code_challenge_score").isNull() |
                col("technical_interview_score").isNull(),
                lit(None).cast("int")
            ).when(
                (col("code_challenge_score") >= 7) &
                (col("technical_interview_score") >= 7),
                1
            ).otherwise(0)
        )
        .drop("first_name", "last_name", "email", "_rescued_data")
    )
    return df
