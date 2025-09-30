#!/usr/bin/env python3
"""
Redis Data Checker - Verify and display data stored in Redis
"""

import redis
import json
import time
from datetime import datetime

class RedisDataChecker:
    def __init__(self):
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

    def test_connection(self):
        """Test Redis connection"""
        try:
            self.redis_client.ping()
            print("✅ Redis connected successfully")
            return True
        except Exception as e:
            print(f"❌ Redis connection failed: {e}")
            return False

    def get_all_keys(self):
        """Get all keys in Redis"""
        try:
            keys = self.redis_client.keys('*')
            return keys
        except Exception as e:
            print(f"Error getting keys: {e}")
            return []

    def display_current_data(self):
        """Display current data in Redis"""
        keys = self.get_all_keys()

        if not keys:
            print("❌ No data found in Redis")
            return

        print(f"\n📊 Found {len(keys)} keys in Redis")
        print("=" * 80)

        # Separate keys by type
        spot_trades = [k for k in keys if k.startswith('spot:trade:')]
        spot_tickers = [k for k in keys if k.startswith('spot:ticker:')]
        futures_trades = [k for k in keys if k.startswith('futures:trade:')]
        futures_tickers = [k for k in keys if k.startswith('futures:ticker:')]

        print(f"🔵 SPOT TRADES ({len(spot_trades)} symbols)")
        for key in sorted(spot_trades):
            data = self.redis_client.hgetall(key)
            symbol = key.split(':')[-1]
            print(f"  {symbol}: ${data.get('price', 'N/A')} | {data.get('side', 'N/A')} | {data.get('timestamp', 'N/A')}")

        print(f"\n📊 SPOT TICKERS ({len(spot_tickers)} symbols)")
        for key in sorted(spot_tickers):
            data = self.redis_client.hgetall(key)
            symbol = key.split(':')[-1]
            change = data.get('change_24h', '0')
            print(f"  {symbol}: ${data.get('price', 'N/A')} | {change}% | {data.get('timestamp', 'N/A')}")

        print(f"\n⚡ FUTURES TRADES ({len(futures_trades)} symbols)")
        for key in sorted(futures_trades):
            data = self.redis_client.hgetall(key)
            symbol = key.split(':')[-1]
            print(f"  {symbol}: ${data.get('price', 'N/A')} | {data.get('side', 'N/A')} | {data.get('timestamp', 'N/A')}")

        print(f"\n📈 FUTURES TICKERS ({len(futures_tickers)} symbols)")
        for key in sorted(futures_tickers):
            data = self.redis_client.hgetall(key)
            symbol = key.split(':')[-1]
            change = data.get('change_24h', '0')
            print(f"  {symbol}: ${data.get('price', 'N/A')} | {change}% | {data.get('timestamp', 'N/A')}")

    def monitor_real_time(self, symbol="BTCUSDT", interval=2):
        """Monitor a specific symbol in real-time"""
        print(f"\n🔍 Real-time monitoring for {symbol}")
        print("Press Ctrl+C to stop...")
        print("=" * 60)

        try:
            while True:
                current_time = datetime.now().strftime('%H:%M:%S')

                # Get spot data
                spot_trade_key = f"spot:trade:{symbol}"
                spot_ticker_key = f"spot:ticker:{symbol}"
                futures_trade_key = f"futures:trade:{symbol}"
                futures_ticker_key = f"futures:ticker:{symbol}"

                spot_trade = self.redis_client.hgetall(spot_trade_key)
                spot_ticker = self.redis_client.hgetall(spot_ticker_key)
                futures_trade = self.redis_client.hgetall(futures_trade_key)
                futures_ticker = self.redis_client.hgetall(futures_ticker_key)

                print(f"\n⏰ {current_time} | Redis Data for {symbol}")

                if spot_trade:
                    print(f"🔵 SPOT TRADE:  ${spot_trade.get('price', 'N/A')} | {spot_trade.get('side', 'N/A')} | {spot_trade.get('timestamp', 'N/A')}")

                if spot_ticker:
                    print(f"📊 SPOT TICKER: ${spot_ticker.get('price', 'N/A')} | {spot_ticker.get('change_24h', 'N/A')}%")

                if futures_trade:
                    print(f"⚡ FUTURES TRADE:  ${futures_trade.get('price', 'N/A')} | {futures_trade.get('side', 'N/A')} | {futures_trade.get('timestamp', 'N/A')}")

                if futures_ticker:
                    print(f"📈 FUTURES TICKER: ${futures_ticker.get('price', 'N/A')} | {futures_ticker.get('change_24h', 'N/A')}%")

                if not any([spot_trade, spot_ticker, futures_trade, futures_ticker]):
                    print(f"❌ No data found for {symbol}")

                time.sleep(interval)

        except KeyboardInterrupt:
            print(f"\n🛑 Stopped monitoring {symbol}")

    def compare_prices(self, symbol="BTCUSDT"):
        """Compare spot vs futures prices for a symbol"""
        spot_trade_key = f"spot:trade:{symbol}"
        spot_ticker_key = f"spot:ticker:{symbol}"
        futures_trade_key = f"futures:trade:{symbol}"
        futures_ticker_key = f"futures:ticker:{symbol}"

        spot_trade = self.redis_client.hgetall(spot_trade_key)
        spot_ticker = self.redis_client.hgetall(spot_ticker_key)
        futures_trade = self.redis_client.hgetall(futures_trade_key)
        futures_ticker = self.redis_client.hgetall(futures_ticker_key)

        print(f"\n💰 Price Comparison for {symbol}")
        print("=" * 50)

        spot_trade_price = float(spot_trade.get('price', 0)) if spot_trade.get('price') else 0
        spot_ticker_price = float(spot_ticker.get('price', 0)) if spot_ticker.get('price') else 0
        futures_trade_price = float(futures_trade.get('price', 0)) if futures_trade.get('price') else 0
        futures_ticker_price = float(futures_ticker.get('price', 0)) if futures_ticker.get('price') else 0

        print(f"🔵 Spot Trade Price:    ${spot_trade_price}")
        print(f"📊 Spot Ticker Price:   ${spot_ticker_price}")
        print(f"⚡ Futures Trade Price: ${futures_trade_price}")
        print(f"📈 Futures Ticker Price: ${futures_ticker_price}")

        if spot_trade_price and futures_trade_price:
            diff = abs(spot_trade_price - futures_trade_price)
            diff_pct = (diff / spot_trade_price * 100) if spot_trade_price > 0 else 0
            print(f"\n📊 Spot vs Futures Difference: ${diff:.4f} ({diff_pct:.4f}%)")

        return {
            'spot_trade': spot_trade_price,
            'spot_ticker': spot_ticker_price,
            'futures_trade': futures_trade_price,
            'futures_ticker': futures_ticker_price
        }

    def clear_all_data(self):
        """Clear all data from Redis (use with caution)"""
        keys = self.get_all_keys()
        if keys:
            response = input(f"⚠️  Are you sure you want to delete {len(keys)} keys? (yes/no): ")
            if response.lower() == 'yes':
                for key in keys:
                    self.redis_client.delete(key)
                print(f"✅ Deleted {len(keys)} keys from Redis")
            else:
                print("❌ Operation cancelled")
        else:
            print("ℹ️  No data to clear")

def main():
    checker = RedisDataChecker()

    if not checker.test_connection():
        return

    while True:
        print(f"\n{'='*60}")
        print("🔍 REDIS DATA CHECKER")
        print("1. Display current data")
        print("2. Monitor real-time (BTCUSDT)")
        print("3. Monitor real-time (custom symbol)")
        print("4. Compare prices (BTCUSDT)")
        print("5. Compare prices (custom symbol)")
        print("6. Clear all data")
        print("7. Exit")
        print("="*60)

        choice = input("Choose an option (1-7): ")

        if choice == '1':
            checker.display_current_data()

        elif choice == '2':
            checker.monitor_real_time("BTCUSDT")

        elif choice == '3':
            symbol = input("Enter symbol (e.g., ETHUSDT): ").upper()
            checker.monitor_real_time(symbol)

        elif choice == '4':
            checker.compare_prices("BTCUSDT")

        elif choice == '5':
            symbol = input("Enter symbol (e.g., ETHUSDT): ").upper()
            checker.compare_prices(symbol)

        elif choice == '6':
            checker.clear_all_data()

        elif choice == '7':
            print("👋 Goodbye!")
            break

        else:
            print("❌ Invalid choice, please try again")

if __name__ == "__main__":
    main()