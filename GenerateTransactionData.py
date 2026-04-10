import json
import random
import uuid
from datetime import datetime, timedelta
# Import master_price_configs từ file StockPrice.py
from StockPrice import master_price_configs


def generate_massive_stock_jsonl(file_path="huge_transactions.jsonl"):
    # 1. Danh mục sàn, loại lệnh, phía giao dịch
    exchanges = ["HOSE", "HNX", "UPCOM"]
    sides = ["BUY", "SELL"]
    order_types = ["MP", "LO", "ATO", "ATC"]

    # Lấy toàn bộ danh sách 25 mã ticker
    all_tickers = list(master_price_configs.keys())

    # 2. Thiết lập thời gian (2010 -> 2026)
    start_date = datetime(2015, 1, 1, 0, 0, 0)
    end_date = datetime(2026, 3, 31, 23, 59, 59)

    current_time = start_date
    total_count = 0

    print(f"Đang sinh dữ liệu JSONL từ {start_date} đến {end_date}...")

    with open(file_path, 'w', encoding='utf-8') as f:
        while current_time <= end_date:
            year = current_time.year

            # Tìm các mã đã niêm yết trong năm hiện tại
            available_tickers = [t for t in all_tickers if year in master_price_configs[t]]

            if not available_tickers:  # Phòng trường hợp năm đó không có mã nào (hiếm)
                current_time += timedelta(minutes=1)
                continue

            # Mỗi phút sinh 10 giao dịch
            for _ in range(10):

                random_second = random.randint(0, 59)
                random_ms = random.randint(0, 999)
                txn_time = current_time + timedelta(seconds=random_second, milliseconds=random_ms)

                ticker = random.choice(available_tickers)
                p_min, p_max = master_price_configs[ticker][year]

                price = round(random.uniform(p_min, p_max), 0)
                volume = random.randint(1, 10000) * 10
                txn = {
                    "txn_id": str(uuid.uuid4()),
                    "timestamp": txn_time.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
                    "ticker": ticker,
                    "side": random.choice(sides),
                    "price": price,
                    "volume": volume,
                    "value": price * volume,
                    "exchange": random.choice(exchanges),
                    "account_id": f"USER_{random.randint(1000972, 9000009, )}",
                    "order_type": random.choice(order_types)
                }
                
                # Introduce nulls in 5-9% of records
                if random.randint(1, 100) <= 6: # Approx 6%
                    field_to_nullify = random.choice(["timestamp", "ticker","side", "exchange", "account_id", "order_type"])
                    txn[field_to_nullify] = None

                # Ghi JSONL
                f.write(json.dumps(txn) + "\n")
                total_count += 1

            current_time += timedelta(minutes=1)

            # Log tiến độ mỗi khi qua 1 tháng
            if current_time.day == 1 and current_time.hour == 0 and current_time.minute == 0:
                print(f"Hoàn thành: {current_time.strftime('%m/%Y')} | Tổng dòng: {total_count:,}")

    print(f"--- XONG ---")
    print(f"Tổng số dòng: {total_count:,}")
    print(f"File lưu tại: {file_path}")


if __name__ == "__main__":
    generate_massive_stock_jsonl()