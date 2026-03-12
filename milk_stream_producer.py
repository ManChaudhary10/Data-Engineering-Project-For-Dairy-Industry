from kafka import KafkaProducer
import pandas as pd
import json
import time
import glob

# connect to Kafka
producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

files = glob.glob("milk_collection_demo_500.csv")

for file in files:

    df = pd.read_csv(file)

    for index, row in df.iterrows():

        message = row.to_dict()

        producer.send("milk_collection_topic", message)

        print("Sent:", message)

producer.flush()