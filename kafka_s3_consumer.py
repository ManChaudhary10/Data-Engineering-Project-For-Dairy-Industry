from kafka import KafkaConsumer
import json
import boto3
import pandas as pd
import io

consumer = KafkaConsumer(
    'milk_collection_topic',
    'cold_chain_topic',
    'retail_sales_topic',
    bootstrap_servers='localhost:9092',
    auto_offset_reset='earliest',
    group_id='dairy-consumer',
    enable_auto_commit=True,
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

print("Consumer started... waiting for messages")


s3 = boto3.client('s3')

bucket = "dairy-data-lake-2026"

print("Kafka consumer started and waiting...")
for message in consumer:

    topic = message.topic
    data = message.value

    df = pd.DataFrame([data])

    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)

    key = f"raw/{topic}/{message.offset}.csv"

    s3.put_object(
        Bucket=bucket,
        Key=key,
        Body=csv_buffer.getvalue()
    )

    print("Uploaded to S3:", key)