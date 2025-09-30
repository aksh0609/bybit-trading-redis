# Bybit Trading Data to Redis Project

## 📁 Project Structure

```
pythonProject/
├── run_spot.py          # 🔵 SINGLE COMMAND FOR SPOT
├── run_futures.py       # ⚡ SINGLE COMMAND FOR FUTURES
│
├── bybit_spot/          # SPOT Trading Client
│   ├── main.py          # SPOT client (robust)
│   └── README.md        # SPOT documentation
│
├── bybit_futures/       # FUTURES Trading Client
│   ├── main.py          # FUTURES client
│   └── README.md        # FUTURES documentation
│
├── utils/               # Utility Tools
│   ├── redis_data_checker.py      # Check Redis data
│   ├── fix_redis_consistency.py   # Fix data conflicts
│   └── README.md        # Utils documentation
│
└── README.md           # This file
```

## 🚀 Quick Start - SINGLE COMMANDS

### For SPOT Trading (Real-time BTC: ~113395, ETH: ~4170):
```bash
python run_spot.py
```

### For FUTURES Trading:
```bash
python run_futures.py
```

## 📊 Redis Insight Output

Both clients create keys in this format:

**SPOT:**
- `bybit_spot:BTC` → ltp, timestamp, original_symbol
- `bybit_spot:ETH` → ltp, timestamp, original_symbol

**FUTURES:**
- `bybit_futures:BTC` → ltp, timestamp, original_symbol
- `bybit_futures:ETH` → ltp, timestamp, original_symbol

## 🔧 Troubleshooting

If you have data issues:
```bash
cd utils
python fix_redis_consistency.py
```

To check current data:
```bash
cd utils
python redis_data_checker.py
```

## ✅ Requirements
- Python 3.7+
- Redis server running
- Internet connection for Bybit API/WebSocket