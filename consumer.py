import json
import os
from kafka import KafkaConsumer
from google.cloud import storage
from datetime import datetime

# Cấu hình GCS
BUCKET_NAME = 'bda-501-final'
PROJECT_ID = 'bda501-492715'
storage_client = storage.Client(project=PROJECT_ID)


def upload_raw_message_to_gcs(payload_str):
    try:
        # Giải mã JSON nhận được từ Kafka
        payload = json.loads(payload_str)
        file_name = payload.get("file_name", "unknown.jsonl")
        raw_data = payload.get("data", "")

        bucket = storage_client.bucket(BUCKET_NAME)
        # Sử dụng tên file gốc từ Producer, có thể thêm tiền tố thư mục
        blob_name = f"transaction_data/{file_name}"

        blob = bucket.blob(blob_name)
        blob.upload_from_string(raw_data, content_type='application/jsonl')

        print(f"✅ Đã đẩy thành công file: {blob_name}")
    except Exception as e:
        print(f"❌ Lỗi khi upload GCS: {e}")



consumer = KafkaConsumer(
    'transaction',
    bootstrap_servers=['localhost:9092'],
    auto_offset_reset='earliest',
    enable_auto_commit=True,
    group_id='gcs-direct-pusher',
    max_partition_fetch_bytes=125829120,
    fetch_max_bytes=125829120,
    value_deserializer=lambda x: x.decode('utf-8')
)

print("--- 📡 Consumer đang đợi message (file tháng) từ Kafka... ---")

try:
    for message in consumer:
        # Gọi hàm xử lý (không cần batch_count nữa vì đã có tên file chuẩn)
        upload_raw_message_to_gcs(message.value)
except KeyboardInterrupt:
    print("Dừng Consumer.")
finally:
    consumer.close()