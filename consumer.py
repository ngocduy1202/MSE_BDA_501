import os
from kafka import KafkaConsumer
from google.cloud import storage

BUCKET_NAME = 'bda-501-final'
PROJECT_ID = 'bda501-492715'
storage_client = storage.Client(project=PROJECT_ID)

def upload_to_gcs(data_list, label):
    try:
        bucket = storage_client.bucket(BUCKET_NAME)
        blob = bucket.blob(f"batch_{label}.txt")
        blob.upload_from_string("\n".join(data_list))
        print(f"Uploaded batch {label} ({len(data_list)} records)")
    except Exception as e:
        print(f"Error: {e}")

consumer = KafkaConsumer(
    'transaction',
    bootstrap_servers=['localhost:9092'],
    auto_offset_reset='earliest',
    enable_auto_commit=True,
    group_id='gcs-consumer-group',
    value_deserializer=lambda x: x.decode('utf-8')
)

buffer = []
batch_count = 0
THRESHOLD = 10000

print(f"--- Consumer listening (Threshold: {THRESHOLD}) ---")

try:
    for message in consumer:
        buffer.append(message.value)
        if len(buffer) >= THRESHOLD:
            batch_count += 1
            upload_to_gcs(buffer, batch_count)
            buffer = []
except KeyboardInterrupt:
    if buffer:
        upload_to_gcs(buffer, "final")
    print("Stopped.")