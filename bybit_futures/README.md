# Bybit FUTURES Trading Client

## 📊 What it does:
- Connects to Bybit FUTURES WebSocket
- Gets real-time futures prices
- Stores data in Redis Insight format

## 🚀 How to run:
```bash
cd bybit_futures
python main.py
```

## 📋 Redis Insight Keys Created:
- `bybit_futures:BTC` → ltp, timestamp, original_symbol
- `bybit_futures:ETH` → ltp, timestamp, original_symbol
- `bybit_futures:SOL` → ltp, timestamp, original_symbol
- `bybit_futures:ADA` → ltp, timestamp, original_symbol
- `bybit_futures:DOT` → ltp, timestamp, original_symbol

## ✅ Features:
- ✅ Real-time FUTURES prices
- ✅ WebSocket connection
- ✅ Redis Insight compatible format
- ✅ Error handling

## 📊 Example Redis Data:
```
Key: bybit_futures:BTC
ltp: 112050.00
timestamp: 2025-09-30T14:15:23
original_symbol: B-BTC_USDT
```

## ⚡ Note:
Futures prices may differ slightly from Spot prices due to different markets.