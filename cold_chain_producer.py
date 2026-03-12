from kafka import KafkaProducer
import pandas as pd
import json
import glob

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

files = glob.glob("ColdChainData/*.csv")

for file in files:

    df = pd.read_csv(file)

    for _, row in df.iterrows():

        message = row.to_dict()

        producer.send("cold_chain_topic", message)

        print("Sent:", message)

producer.flush()