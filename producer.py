import json
import sys
from kafka import KafkaProducer
from GenerateTransactionData import generate_month_data


def start_pipeline():
    MAX_SIZE = 157286400  # 150MB quy đổi ra bytes
    try:
        producer = KafkaProducer(
            bootstrap_servers=['localhost:9092'],
            max_request_size=MAX_SIZE,
            value_serializer=lambda x: x.encode('utf-8'),
            compression_type='gzip',
            buffer_memory=MAX_SIZE * 2,
            request_timeout_ms=60000
        )
    except Exception as e:
        print(f"Lỗi khởi tạo Kafka Producer: {e}")
        return

    topic_name = 'transaction'
    start_year = 2015
    end_year = 2016
    end_month_limit = 3

    print(f"--- 🚀 Bắt đầu Pipeline gửi file tháng lên Kafka ---")

    for year in range(start_year, end_year + 1):
        max_month = 12 if year < end_year else end_month_limit

        for month in range(1, max_month + 1):
            records, file_name = generate_month_data(year, month)

            if not records:
                continue

            print(f"📦 Đang đóng gói {len(records):,} bản ghi của file {file_name}...")

            massive_jsonl_string = "\n".join([json.dumps(r) for r in records])

            try:
                payload = {
                    "file_name": file_name,
                    "data": massive_jsonl_string
                }
                print(f"📤 Đang đẩy message (~{sys.getsizeof(massive_jsonl_string) / 1024 / 1024:.2f} MB) lên Kafka...")
                producer.send(topic_name, value= json.dumps(payload))

                producer.flush()
                print(f"Đã gửi thành công file tháng {month:02d}/{year}")
            except Exception as e:
                print(f"Lỗi khi gửi file {file_name}: {e}")

            del records
            del massive_jsonl_string


    producer.close()
    print("\n--- 🏁 TẤT CẢ ĐÃ HOÀN THÀNH ---")


if __name__ == "__main__":
    try:
        start_pipeline()
    except KeyboardInterrupt:
        print("\n⚠️ Đã dừng bởi người dùng.")