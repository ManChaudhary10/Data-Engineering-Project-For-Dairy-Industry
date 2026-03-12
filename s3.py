import boto3
import pandas as pd
import psycopg2
import io

# Connect to S3
s3 = boto3.client("s3")
bucket = "dairy-data-lake-2026"

# Connect to PostgreSQL
conn = psycopg2.connect(
    host="localhost",
    database="dairy_supply_chain",
    user="postgres",
    password="Manchau@1010",
    port="5432"
)

cursor = conn.cursor()

# --------------------------
# LOAD COLD CHAIN DATA
# --------------------------

response = s3.list_objects_v2(Bucket=bucket, Prefix="raw/cold_chain_topic")

for file in response["Contents"]:

    key = file["Key"]

    obj = s3.get_object(Bucket=bucket, Key=key)

    df = pd.read_csv(io.BytesIO(obj["Body"].read()))

    for _, row in df.iterrows():

       cursor.execute(
    """
    INSERT INTO cold_chain_monitoring
    (temperature, latitude, longitude, milk_volume_liters, timestamp,
     center_id, tanker_id, status, destination_plant, trip_id,
     route_id, driver_id, sensor_id)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """,
    (
        row["temperature"],
        row["latitude"],
        row["longitude"],
        row["milk_volume_liters"],
        row["timestamp"],
        row["center_id"],
        row["tanker_id"],
        row["status"],
        row["destination_plant"],
        row["trip_id"],
        row["route_id"],
        row["driver_id"],
        row["sensor_id"]
    )
)
print("Cold chain data loaded successfully")


# --------------------------
# LOAD RETAIL SALES DATA
# --------------------------

response = s3.list_objects_v2(Bucket=bucket, Prefix="raw/retail_sales_topic")

for file in response["Contents"]:

    key = file["Key"]

    obj = s3.get_object(Bucket=bucket, Key=key)

    df = pd.read_csv(io.BytesIO(obj["Body"].read()))

    for _, row in df.iterrows():

        cursor.execute(
            """
            INSERT INTO retail_sales VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """,
            tuple(row)
        )

print("Retail sales data loaded successfully")

conn.commit()
conn.close()