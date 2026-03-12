import boto3
import pandas as pd
import psycopg2
import io

# Connect S3
s3 = boto3.client("s3")
bucket = "dairy-data-lake-2026"

# Connect PostgreSQL
conn = psycopg2.connect(
    host="localhost",
    database="dairy_supply_chain",
    user="postgres",
    password="Manchau@1010"
)

cursor = conn.cursor()

# Read files from S3
response = s3.list_objects_v2(
    Bucket=bucket,
    Prefix="raw/milk_collection_topic"
)

for file in response["Contents"]:

    key = file["Key"]

    obj = s3.get_object(Bucket=bucket, Key=key)

    df = pd.read_csv(io.BytesIO(obj["Body"].read()))

    for _, row in df.iterrows():

        cursor.execute(
            """
            INSERT INTO milk_collection
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            tuple(row)
        )

conn.commit()

print("Milk collection data loaded successfully")