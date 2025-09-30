#!/usr/bin/env python3
"""
Bybit Spot ROBUST - Uses REST API + WebSocket with fallback
Gets actual current prices (BTC: ~113395, ETH: ~4170)
"""

import requests
import websocket
import json
import redis
import threading
import time
from datetime import datetime
import ssl
import logging

# Disable urllib3 warnings
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Setup logging
logging.basicConfig(level=logging.WARNING)

class BybitSpotRobust:
    def __init__(self):
        # Redis connection
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

        # WebSocket connection
        self.ws = None
        self.running = False
        self.use_rest_fallback = False

        # Symbol mapping
        self.symbols = {
            "BTCUSDT": "BTC",
            "ETHUSDT": "ETH",
            "ADAUSDT": "ADA",
            "SOLUSDT": "SOL",
            "DOTUSDT": "DOT",
            "BNBUSDT": "BNB",
            "XRPUSDT": "XRP",
            "MATICUSDT": "MATIC",
            "LINKUSDT": "LINK",
            "UNIUSDT": "UNI"
        }

        # Clear old data
        self.clear_old_data()

    def clear_old_data(self):
        """Clear old data"""
        try:
            old_keys = self.redis_client.keys("bybit_spot:*")
            if old_keys:
                for key in old_keys:
                    self.redis_client.delete(key)
                print(f"🧹 Cleared {len(old_keys)} old keys")
        except Exception as e:
            print(f"Error clearing data: {e}")

    def test_redis(self):
        """Test Redis"""
        try:
            self.redis_client.ping()
            print("✅ Redis connected")
            return True
        except Exception as e:
            print(f"❌ Redis failed: {e}")
            return False

    def store_price(self, symbol, price):
        """Store price in Redis"""
        try:
            short_symbol = self.symbols.get(symbol, symbol)
            key = f"bybit_spot:{short_symbol}"

            data = {
                'ltp': str(price),
                'timestamp': datetime.now().isoformat(),
                'original_symbol': f"B-{symbol.replace('USDT', '_USDT')}"
            }

            self.redis_client.hset(key, mapping=data)
            self.redis_client.expire(key, 3600)

            print(f"💰 {short_symbol}: ${price}")
            return True

        except Exception as e:
            print(f"❌ Store error: {e}")
            return False

    def get_prices_via_rest(self):
        """Get prices via REST API as fallback"""
        try:
            url = "https://api.bybit.com/v5/market/tickers"
            params = {"category": "spot"}

            response = requests.get(url, params=params, timeout=10, verify=False)
            data = response.json()

            if data.get('retCode') == 0 and 'result' in data:
                tickers = data['result'].get('list', [])

                count = 0
                for ticker in tickers:
                    symbol = ticker.get('symbol')
                    price = ticker.get('lastPrice')

                    if symbol and price and symbol in self.symbols:
                        try:
                            price_float = float(price)
                            self.store_price(symbol, price_float)
                            count += 1
                        except:
                            pass

                print(f"📡 REST API: Updated {count} prices")
                return True

        except Exception as e:
            print(f"❌ REST API error: {e}")
            return False

    def rest_api_loop(self):
        """Continuous REST API updates"""
        while self.running:
            if self.use_rest_fallback:
                self.get_prices_via_rest()
                time.sleep(5)  # Update every 5 seconds via REST
            else:
                time.sleep(1)

    def on_message(self, ws, message):
        """Handle WebSocket messages"""
        try:
            data = json.loads(message)

            if data.get('success'):
                print("✅ WebSocket subscribed")
                return

            # Handle ticker data
            if 'topic' in data and 'tickers' in data['topic']:
                if 'data' in data:
                    ticker_data = data['data']
                    if isinstance(ticker_data, list):
                        ticker_data = ticker_data[0] if ticker_data else {}

                    symbol = ticker_data.get('symbol')
                    price = ticker_data.get('lastPrice')

                    if symbol and price and symbol in self.symbols:
                        try:
                            price_float = float(price)
                            self.store_price(symbol, price_float)
                        except:
                            pass

        except Exception as e:
            print(f"❌ WebSocket message error: {e}")

    def on_open(self, ws):
        """WebSocket opened"""
        print("🔗 WebSocket connected")
        self.use_rest_fallback = False

        # Subscribe to tickers
        subscriptions = [f"tickers.{symbol}" for symbol in self.symbols.keys()]

        message = {
            "op": "subscribe",
            "args": subscriptions
        }

        try:
            ws.send(json.dumps(message))
            print(f"📡 WebSocket: Subscribed to {len(subscriptions)} tickers")
        except Exception as e:
            print(f"❌ Subscription error: {e}")

    def on_error(self, ws, error):
        """WebSocket error"""
        print(f"❌ WebSocket error: {error}")
        print("🔄 Switching to REST API fallback...")
        self.use_rest_fallback = True

    def on_close(self, ws, close_status_code, close_msg):
        """WebSocket closed"""
        print(f"🔚 WebSocket closed: {close_status_code}")
        print("🔄 Switching to REST API fallback...")
        self.use_rest_fallback = True

    def start_websocket(self):
        """Start WebSocket with error handling"""
        while self.running:
            try:
                print("🚀 Attempting WebSocket connection...")

                self.ws = websocket.WebSocketApp(
                    "wss://stream.bybit.com/v5/public/spot",
                    on_message=self.on_message,
                    on_open=self.on_open,
                    on_error=self.on_error,
                    on_close=self.on_close
                )

                self.ws.run_forever(
                    sslopt={"cert_reqs": ssl.CERT_NONE},
                    ping_interval=30,
                    ping_timeout=10
                )

            except Exception as e:
                print(f"❌ WebSocket connection failed: {e}")

            if self.running:
                print("🔄 WebSocket failed, using REST API...")
                self.use_rest_fallback = True
                time.sleep(10)  # Wait before retry

    def monitor_redis(self):
        """Monitor Redis data"""
        while self.running:
            time.sleep(15)

            keys = self.redis_client.keys("bybit_spot:*")
            if keys:
                print(f"\n📊 === CURRENT PRICES ({len(keys)} symbols) ===")

                # Show BTC and ETH first
                priority_symbols = ['BTC', 'ETH']
                other_symbols = []

                for key in sorted(keys):
                    try:
                        data = self.redis_client.hgetall(key)
                        symbol = key.split(':')[1]
                        price = data.get('ltp', 'N/A')
                        timestamp = data.get('timestamp', '')[:19]

                        line = f"   {symbol}: ${price} | {timestamp}"

                        if symbol in priority_symbols:
                            print(line)
                        else:
                            other_symbols.append(line)
                    except:
                        pass

                # Show other symbols
                for line in other_symbols:
                    print(line)

                mode = "WebSocket" if not self.use_rest_fallback else "REST API"
                print(f"   Source: {mode}")
                print("=" * 50)

    def start(self):
        """Start the client"""
        print("""
        ╔══════════════════════════════════════════════════════════════╗
        ║              🔵 BYBIT SPOT ROBUST CLIENT 🔵                 ║
        ║           WebSocket + REST API Fallback                     ║
        ║              Getting REAL Current Prices                     ║
        ╚══════════════════════════════════════════════════════════════╝
        """)

        if not self.test_redis():
            return

        self.running = True

        print("🎯 Target: Get real BTC (~113395) and ETH (~4170) prices")
        print("📊 Format: bybit_spot:BTC with ltp, timestamp, original_symbol")
        print("🔄 Auto-fallback: WebSocket → REST API if connection fails")
        print("🚀 Starting...")
        print("="*66)

        # Get initial prices via REST API
        print("📡 Getting initial prices via REST API...")
        self.get_prices_via_rest()

        # Start threads
        rest_thread = threading.Thread(target=self.rest_api_loop)
        rest_thread.daemon = True
        rest_thread.start()

        monitor_thread = threading.Thread(target=self.monitor_redis)
        monitor_thread.daemon = True
        monitor_thread.start()

        websocket_thread = threading.Thread(target=self.start_websocket)
        websocket_thread.daemon = True
        websocket_thread.start()

        # Keep main thread alive
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Stopping...")
            self.running = False

def main():
    client = BybitSpotRobust()
    client.start()

if __name__ == "__main__":
    main()