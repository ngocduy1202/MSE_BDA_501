import json
import random
import uuid
import calendar
from datetime import datetime, timedelta
from StockPrice import master_price_configs


def generate_month_data(year, month):
    exchanges = ["HOSE", "HNX", "UPCOM"]
    sides = ["BUY", "SELL"]
    order_types = ["MP", "LO", "ATO", "ATC"]
    all_tickers = list(master_price_configs.keys())

    available_tickers = [t for t in all_tickers if year in master_price_configs[t]]
    if not available_tickers:
        return [], None

    file_path = f"transaction_{year}_{month:02d}.jsonl"
    data_list = []

    print(f"--- Đang tạo dữ liệu cho tháng {month:02d}/{year} ---")
    same_txn_id = str(uuid.uuid4())
    with open(file_path, 'w', encoding='utf-8') as f:
        _, last_day = calendar.monthrange(year, month)
        for day in range(1, last_day + 1):
            for hour in range(24):
                for minute in range(60):
                    # Mỗi phút sinh 10 giao dịch
                    for _ in range(10):
                        txn_time = datetime(year, month, day, hour, minute) + \
                                   timedelta(seconds=random.randint(0, 59),
                                             milliseconds=random.randint(0, 999))

                        ticker = random.choice(available_tickers)
                        p_min, p_max = master_price_configs[ticker][year]
                        price = round(random.uniform(p_min, p_max), 0)
                        volume = random.randint(1, 1000) * 10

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

                        # Gây nhiễu dữ liệu 6%
                        if random.randint(1, 100) <= 6:
                            field = random.choice(
                                ["timestamp", "ticker", "side", "exchange", "account_id", "order_type"])
                            txn[field] = None

                            # Gây nhiễu dữ liệu trùng txn_id khoảng 3%
                            if random.randint(1, 100) <= 3:
                                field_txn_id = "txn_id"
                                txn[field_txn_id] = same_txn_id

                            # Gây nhiễu dữ liệu  timestamp sai format khoảng 3%
                            if random.randint(1, 100) <= 3:
                                field_txn_timestamp = "timestamp"
                                txn[field_txn_timestamp] = txn_time.strftime("%d-%m-%YT%H:%M:%S.%f")[:-3] + "Z"

                        # Ghi vào file local
                        f.write(json.dumps(txn) + "\n")
                        # Thêm vào list để trả về
                        data_list.append(txn)

    return data_list, file_path