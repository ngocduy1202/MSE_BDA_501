import json
import random
import uuid
import calendar
from datetime import datetime, timedelta
# Import master_price_configs từ file StockPrice.py
from StockPrice import master_price_configs


def generate_massive_stock_jsonl():
    # 1. Danh mục sàn, loại lệnh, phía giao dịch
    exchanges = ["HOSE", "HNX", "UPCOM"]
    sides = ["BUY", "SELL"]
    order_types = ["MP", "LO", "ATO", "ATC"]

    all_tickers = list(master_price_configs.keys())

    # 2. Thiết lập thời gian (2015 -> 2026)
    start_year = 2015
    end_year = 2026
    # Giới hạn đến tháng 3/2026 như code cũ của bạn
    end_month_limit = 3

    print(f"Bắt đầu sinh dữ liệu từ năm {start_year} đến tháng {end_month_limit}/{end_year}...")
    same_txn_id = str(uuid.uuid4())
    for year in range(start_year, end_year + 1):
        # Xác định tháng kết thúc cho năm hiện tại
        max_month = 12
        if year == end_year:
            max_month = end_month_limit

        for month in range(1, max_month + 1):
            file_path = f"transaction_{year}_{month:02d}.jsonl"
            total_count_month = 0

            # Tìm các mã đã niêm yết trong năm hiện tại
            available_tickers = [t for t in all_tickers if year in master_price_configs[t]]

            if not available_tickers:
                continue

            print(f"Đang tạo file: {file_path}...", end='\r')

            with open(file_path, 'w', encoding='utf-8') as f:
                # Lấy số ngày trong tháng
                _, last_day = calendar.monthrange(year, month)

                for day in range(1, last_day + 1):
                    for hour in range(24):
                        for minute in range(60):
                            current_time = datetime(year, month, day, hour, minute)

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
                                    "account_id": f"USER_{random.randint(1000972, 9000009)}",
                                    "order_type": random.choice(order_types)
                                }

                                # Gây nhiễu dữ liệu (Nulls) khoảng 6%
                                if random.randint(1, 100) <= 6:
                                    field_to_nullify = random.choice(
                                        ["timestamp", "ticker", "side", "exchange", "account_id", "order_type"])
                                    txn[field_to_nullify] = None

                                # Gây nhiễu dữ liệu trùng txn_id khoảng 3%
                                if random.randint(1, 100) <= 3:
                                    field_txn_id = "txn_id"
                                    txn[field_txn_id] = same_txn_id


                                # Gây nhiễu dữ liệu  timestamp sai format khoảng 3%
                                if random.randint(1, 100) <= 3:
                                    field_txn_timestamp = "timestamp"
                                    txn[field_txn_timestamp] = txn_time.strftime("%d-%m-%YT%H:%M:%S.%f")[:-3] + "Z"

                                f.write(json.dumps(txn) + "\n")
                                total_count_month += 1

            print(f"Hoàn thành: {file_path} | Tổng dòng: {total_count_month:,}")

    print(f"\n--- TẤT CẢ ĐÃ XONG ---")


# Gọi hàm để thực thi
if __name__ == "__main__":
    generate_massive_stock_jsonl()