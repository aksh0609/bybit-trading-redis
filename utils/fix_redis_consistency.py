#!/usr/bin/env python3
"""
Redis Data Consistency Fixer
Clears conflicting data and ensures consistent format
"""

import redis
import json
import time
from datetime import datetime

class RedisConsistencyFixer:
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

    def analyze_data_conflicts(self):
        """Analyze and show conflicting data patterns"""
        print("\n🔍 ANALYZING REDIS DATA CONFLICTS...")
        print("=" * 60)

        # Get all keys
        all_keys = self.redis_client.keys('*')

        # Group keys by pattern
        patterns = {
            'futures_trade': [],
            'futures_ticker': [],
            'spot_trade': [],
            'spot_ticker': [],
            'bybit_trades': [],
            'bybit_price': [],
            'other': []
        }

        for key in all_keys:
            if key.startswith('futures:trade:'):
                patterns['futures_trade'].append(key)
            elif key.startswith('futures:ticker:'):
                patterns['futures_ticker'].append(key)
            elif key.startswith('spot:trade:'):
                patterns['spot_trade'].append(key)
            elif key.startswith('spot:ticker:'):
                patterns['spot_ticker'].append(key)
            elif key.startswith('bybit:trades:'):
                patterns['bybit_trades'].append(key)
            elif key.startswith('bybit:price:'):
                patterns['bybit_price'].append(key)
            else:
                patterns['other'].append(key)

        print("📊 CURRENT DATA PATTERNS:")
        for pattern, keys in patterns.items():
            if keys:
                print(f"  {pattern.upper()}: {len(keys)} keys")
                for key in keys[:3]:  # Show first 3 keys
                    print(f"    - {key}")
                if len(keys) > 3:
                    print(f"    ... and {len(keys) - 3} more")

        # Check for data conflicts
        print(f"\n⚠️  POTENTIAL CONFLICTS:")

        # Check if we have both formats for same symbols
        futures_symbols = set(key.split(':')[2] for key in patterns['futures_trade'] + patterns['futures_ticker'])
        bybit_symbols = set(key.split(':')[2] for key in patterns['bybit_trades'] + patterns['bybit_price'])

        conflicts = futures_symbols.intersection(bybit_symbols)
        if conflicts:
            print(f"  - Multiple formats for symbols: {', '.join(conflicts)}")

            # Show specific examples
            for symbol in list(conflicts)[:2]:  # Show first 2 conflicts
                print(f"\n    EXAMPLE CONFLICT FOR {symbol}:")

                # Check futures format
                futures_trade_key = f"futures:trade:{symbol}"
                futures_ticker_key = f"futures:ticker:{symbol}"
                bybit_trade_key = f"bybit:trades:{symbol}"
                bybit_price_key = f"bybit:price:{symbol}"

                if self.redis_client.exists(futures_trade_key):
                    futures_trade = self.redis_client.hgetall(futures_trade_key)
                    print(f"      futures:trade:{symbol} price: {futures_trade.get('price', 'N/A')}")

                if self.redis_client.exists(futures_ticker_key):
                    futures_ticker = self.redis_client.hgetall(futures_ticker_key)
                    print(f"      futures:ticker:{symbol} price: {futures_ticker.get('price', 'N/A')}")

                if self.redis_client.exists(bybit_trade_key):
                    try:
                        bybit_trade = self.redis_client.get(bybit_trade_key)
                        if bybit_trade:
                            trade_data = json.loads(bybit_trade)
                            print(f"      bybit:trades:{symbol} price: {trade_data.get('price', 'N/A')}")
                    except:
                        print(f"      bybit:trades:{symbol}: Invalid JSON data")

                if self.redis_client.exists(bybit_price_key):
                    bybit_price = self.redis_client.get(bybit_price_key)
                    print(f"      bybit:price:{symbol} price: {bybit_price}")

        return patterns, conflicts

    def clean_conflicting_data(self, patterns, conflicts):
        """Clean conflicting data formats"""
        print(f"\n🧹 CLEANING CONFLICTING DATA...")

        if not conflicts:
            print("✅ No conflicts found - data is already consistent!")
            return

        # Ask user which format to keep
        print(f"\nFound conflicts for symbols: {', '.join(conflicts)}")
        print("\nWhich data format should we keep?")
        print("1. 🎯 futures:* and spot:* format (RECOMMENDED - used by your main script)")
        print("2. 📊 bybit:* format")
        print("3. ❌ Cancel cleaning")

        while True:
            choice = input("\nEnter choice (1-3): ").strip()

            if choice == "1":
                # Keep futures/spot format, remove bybit format
                keys_to_delete = patterns['bybit_trades'] + patterns['bybit_price']
                print(f"\n🗑️  Will delete {len(keys_to_delete)} bybit:* keys...")

                if keys_to_delete:
                    confirm = input("Are you sure? (yes/no): ").strip().lower()
                    if confirm == 'yes':
                        deleted_count = 0
                        for key in keys_to_delete:
                            try:
                                self.redis_client.delete(key)
                                deleted_count += 1
                            except Exception as e:
                                print(f"❌ Error deleting {key}: {e}")

                        print(f"✅ Deleted {deleted_count} conflicting keys")
                        print("✅ Data consistency restored!")
                    else:
                        print("❌ Cleaning cancelled")
                break

            elif choice == "2":
                # Keep bybit format, remove futures/spot format
                keys_to_delete = (patterns['futures_trade'] + patterns['futures_ticker'] +
                                patterns['spot_trade'] + patterns['spot_ticker'])
                print(f"\n🗑️  Will delete {len(keys_to_delete)} futures:* and spot:* keys...")

                if keys_to_delete:
                    confirm = input("Are you sure? (yes/no): ").strip().lower()
                    if confirm == 'yes':
                        deleted_count = 0
                        for key in keys_to_delete:
                            try:
                                self.redis_client.delete(key)
                                deleted_count += 1
                            except Exception as e:
                                print(f"❌ Error deleting {key}: {e}")

                        print(f"✅ Deleted {deleted_count} conflicting keys")
                        print("✅ Data consistency restored!")
                    else:
                        print("❌ Cleaning cancelled")
                break

            elif choice == "3":
                print("❌ Cleaning cancelled")
                break

            else:
                print("❌ Invalid choice. Please enter 1, 2, or 3.")

    def verify_data_consistency(self):
        """Verify that data is now consistent"""
        print(f"\n✅ VERIFYING DATA CONSISTENCY...")
        print("=" * 50)

        # Re-analyze after cleaning
        all_keys = self.redis_client.keys('*')

        # Group by symbol to check consistency
        symbol_data = {}

        for key in all_keys:
            parts = key.split(':')
            if len(parts) >= 3:
                symbol = parts[2]
                if symbol not in symbol_data:
                    symbol_data[symbol] = []
                symbol_data[symbol].append(key)

        print(f"📊 Found data for {len(symbol_data)} symbols:")

        for symbol, keys in symbol_data.items():
            print(f"\n  {symbol}:")

            # Get latest prices from each source
            prices = {}

            for key in keys:
                try:
                    if ':trade:' in key or ':ticker:' in key:
                        # Hash format
                        data = self.redis_client.hgetall(key)
                        price = data.get('price', 'N/A')
                        timestamp = data.get('timestamp', 'N/A')
                        prices[key] = {'price': price, 'timestamp': timestamp, 'type': 'hash'}
                    else:
                        # String format
                        data = self.redis_client.get(key)
                        if data:
                            try:
                                json_data = json.loads(data)
                                price = json_data.get('price', data)
                            except:
                                price = data
                            prices[key] = {'price': price, 'timestamp': 'N/A', 'type': 'string'}

                except Exception as e:
                    prices[key] = {'price': f'ERROR: {e}', 'timestamp': 'N/A', 'type': 'error'}

            # Display prices
            for key, data in prices.items():
                price_str = f"${data['price']}" if data['price'] != 'N/A' else data['price']
                print(f"    {key}: {price_str} ({data['timestamp']})")

        print(f"\n{'='*50}")
        print("✅ Verification complete!")

    def monitor_real_time_consistency(self, symbol="BTCUSDT", duration=30):
        """Monitor real-time data consistency for a specific symbol"""
        print(f"\n📡 MONITORING REAL-TIME CONSISTENCY FOR {symbol}")
        print(f"⏱️  Duration: {duration} seconds")
        print("=" * 60)

        start_time = time.time()

        try:
            while time.time() - start_time < duration:
                current_time = datetime.now().strftime('%H:%M:%S')

                # Get all data for this symbol
                symbol_keys = self.redis_client.keys(f'*{symbol}*')

                print(f"\n⏰ {current_time} | {symbol} Data:")

                for key in sorted(symbol_keys):
                    try:
                        if ':' in key and ('trade' in key or 'ticker' in key):
                            # Hash format
                            data = self.redis_client.hgetall(key)
                            price = data.get('price', 'N/A')
                            timestamp = data.get('timestamp', 'N/A')
                            print(f"  {key}: ${price} (updated: {timestamp})")
                        else:
                            # String format
                            data = self.redis_client.get(key)
                            if data:
                                try:
                                    json_data = json.loads(data)
                                    price = json_data.get('price', data)
                                except:
                                    price = data
                                print(f"  {key}: ${price}")

                    except Exception as e:
                        print(f"  {key}: ERROR - {e}")

                time.sleep(3)

        except KeyboardInterrupt:
            print(f"\n🛑 Monitoring stopped")

    def run(self):
        """Run the consistency fixer"""
        print("""
        ╔══════════════════════════════════════════════════════════════╗
        ║                🔧 REDIS CONSISTENCY FIXER 🔧                ║
        ║              Fix Data Format Conflicts                      ║
        ╚══════════════════════════════════════════════════════════════╝
        """)

        if not self.test_connection():
            return

        while True:
            print(f"\n{'='*60}")
            print("🔧 REDIS CONSISTENCY FIXER")
            print("1. 🔍 Analyze data conflicts")
            print("2. 🧹 Clean conflicting data")
            print("3. ✅ Verify data consistency")
            print("4. 📡 Monitor real-time consistency")
            print("5. 🚀 Full fix process (analyze + clean + verify)")
            print("6. 🚪 Exit")
            print("="*60)

            choice = input("Choose an option (1-6): ").strip()

            if choice == "1":
                patterns, conflicts = self.analyze_data_conflicts()

            elif choice == "2":
                patterns, conflicts = self.analyze_data_conflicts()
                self.clean_conflicting_data(patterns, conflicts)

            elif choice == "3":
                self.verify_data_consistency()

            elif choice == "4":
                symbol = input("Enter symbol to monitor (default: BTCUSDT): ").strip().upper()
                if not symbol:
                    symbol = "BTCUSDT"
                duration = input("Enter duration in seconds (default: 30): ").strip()
                try:
                    duration = int(duration) if duration else 30
                except:
                    duration = 30
                self.monitor_real_time_consistency(symbol, duration)

            elif choice == "5":
                print("\n🚀 RUNNING FULL FIX PROCESS...")
                patterns, conflicts = self.analyze_data_conflicts()
                if conflicts:
                    self.clean_conflicting_data(patterns, conflicts)
                self.verify_data_consistency()
                print("\n✅ Full fix process completed!")

            elif choice == "6":
                print("👋 Goodbye!")
                break

            else:
                print("❌ Invalid choice, please try again")

def main():
    fixer = RedisConsistencyFixer()
    fixer.run()

if __name__ == "__main__":
    main()