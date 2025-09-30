# Bybit SPOT Trading Client

## 📊 What it does:
- Connects to Bybit SPOT WebSocket/API
- Gets real-time spot prices (BTC: ~113395, ETH: ~4170)
- Stores data in Redis Insight format

## 🚀 How to run:
```bash
cd bybit_spot
python main.py
```

## 📋 Redis Insight Keys Created:
- `bybit_spot:BTC` → ltp, timestamp, original_symbol
- `bybit_spot:ETH` → ltp, timestamp, original_symbol
- `bybit_spot:SOL` → ltp, timestamp, original_symbol
- `bybit_spot:ADA` → ltp, timestamp, original_symbol
- `bybit_spot:DOT` → ltp, timestamp, original_symbol
- `bybit_spot:BNB` → ltp, timestamp, original_symbol
- `bybit_spot:XRP` → ltp, timestamp, original_symbol
- `bybit_spot:MATIC` → ltp, timestamp, original_symbol
- `bybit_spot:LINK` → ltp, timestamp, original_symbol
- `bybit_spot:UNI` → ltp, timestamp, original_symbol

## ✅ Features:
- ✅ Real-time SPOT prices
- ✅ WebSocket + REST API fallback
- ✅ Auto-reconnection on errors
- ✅ Redis Insight compatible format
- ✅ Error handling & recovery

## 📊 Example Redis Data:
```
Key: bybit_spot:BTC
ltp: 113395.50
timestamp: 2025-09-30T14:15:23
original_symbol: B-BTC_USDT
```