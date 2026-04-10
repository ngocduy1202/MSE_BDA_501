import time
from kafka import KafkaProducer
from GenerateTransactionData import generate_massive_stock_jsonl


def publish_to_kafka():
    producer = KafkaProducer(
        bootstrap_servers=['localhost:9092'],
        value_serializer=lambda x: x.encode('utf-8')
    )

    topic_name = 'transaction'
    count = 0

    print("--- Producer sending data ---")
    try:
        generate_massive_stock_jsonl()

        while True:
            message = f"Record {count}: Hello Kafka"
            producer.send(topic_name, value=message)
            count += 1
            if count % 1000 == 0:
                print(f"Sent {count} messages")
            time.sleep(0.001)
    except KeyboardInterrupt:
        producer.flush()
        producer.close()

if __name__ == "__main__":
    generate_massive_stock_jsonl()