#!/usr/bin/env python3
"""
Bybit Futures Redis - Format exactly like coindcx_futures:BTC screenshot
Creates keys like: bybit_futures:BTC with ltp, timestamp, original_symbol
"""

import websocket
import json
import redis
import threading
import time
from datetime import datetime
import logging
import ssl

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class BybitFuturesRedis:
    def __init__(self):
        # Redis connection
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

        # WebSocket connection
        self.ws_futures = None
        self.running = False

        # Futures symbols mapping
        self.futures_symbols = {
            "BTCUSDT": "BTC",
            "ETHUSDT": "ETH",
            "ADAUSDT": "ADA",
            "SOLUSDT": "SOL",
            "DOTUSDT": "DOT"
        }

        # Clear any existing conflicting data
        self.clear_old_data()

    def clear_old_data(self):
        """Clear any old conflicting data"""
        try:
            # Remove old format keys
            old_keys = self.redis_client.keys("bybit:*") + self.redis_client.keys("futures:*") + self.redis_client.keys("spot:*")
            if old_keys:
                for key in old_keys:
                    self.redis_client.delete(key)
                logger.info(f"🧹 Cleared {len(old_keys)} old format keys")
        except Exception as e:
            logger.error(f"Error clearing old data: {e}")

    def test_redis(self):
        """Test Redis connection"""
        try:
            self.redis_client.ping()
            logger.info("✅ Redis connected successfully")
            return True
        except Exception as e:
            logger.error(f"❌ Redis connection failed: {e}")
            return False

    def format_symbol(self, bybit_symbol):
        """Convert BTCUSDT to BTC format"""
        return self.futures_symbols.get(bybit_symbol, bybit_symbol)

    def store_futures_data(self, symbol, price, original_symbol):
        """Store data in exact format like screenshot"""
        try:
            # Convert BTCUSDT -> BTC
            short_symbol = self.format_symbol(symbol)

            # Create key like: bybit_futures:BTC
            redis_key = f"bybit_futures:{short_symbol}"

            # Get current timestamp in ISO format
            current_timestamp = datetime.now().isoformat()

            # Create data exactly like screenshot
            data = {
                'ltp': str(price),  # Last Traded Price
                'timestamp': current_timestamp,
                'original_symbol': f"B-{original_symbol}"  # B-BTC_USDT format
            }

            # Store in Redis
            self.redis_client.hset(redis_key, mapping=data)
            self.redis_client.expire(redis_key, 3600)  # 1 hour TTL

            # Terminal output
            print(f"📊 bybit_futures:{short_symbol} | LTP: {price} | {current_timestamp[:19]}")

            return True

        except Exception as e:
            logger.error(f"Error storing data: {e}")
            return False

    def process_futures_trades(self, data, timestamp):
        """Process futures trade data"""
        data_items = data.get('data', [])
        if not isinstance(data_items, list):
            data_items = [data_items]

        for trade in data_items:
            if not isinstance(trade, dict):
                continue

            symbol = trade.get('s', 'UNKNOWN')
            price_str = trade.get('p', '0')

            # Validation
            try:
                price = float(price_str)
                if price <= 0 or not symbol or symbol == 'UNKNOWN':
                    continue
            except (ValueError, TypeError):
                continue

            # Only process if it's one of our tracked symbols
            if symbol in self.futures_symbols:
                self.store_futures_data(symbol, price, symbol.replace('USDT', '_USDT'))

    def process_futures_tickers(self, data, timestamp):
        """Process futures ticker data"""
        data_items = data.get('data', [])
        if not isinstance(data_items, list):
            data_items = [data_items]

        for ticker in data_items:
            if not isinstance(ticker, dict):
                continue

            symbol = ticker.get('symbol', 'UNKNOWN')
            last_price_str = ticker.get('lastPrice', '0')

            # Validation
            try:
                last_price = float(last_price_str)
                if last_price <= 0 or not symbol or symbol == 'UNKNOWN':
                    continue
            except (ValueError, TypeError):
                continue

            # Only process if it's one of our tracked symbols
            if symbol in self.futures_symbols:
                self.store_futures_data(symbol, last_price, symbol.replace('USDT', '_USDT'))

    def on_futures_message(self, _ws, message):
        """Handle FUTURES WebSocket messages"""
        try:
            data = json.loads(message)

            if data.get('success'):
                logger.info(f"✅ FUTURES Subscription: {data}")
                return

            if 'topic' in data and 'data' in data:
                topic = data['topic']
                timestamp = datetime.now().strftime('%H:%M:%S')

                if 'publicTrade' in topic:
                    self.process_futures_trades(data, timestamp)
                elif 'tickers' in topic:
                    self.process_futures_tickers(data, timestamp)

        except Exception as e:
            logger.error(f"Error processing futures message: {e}")

    def on_error(self, _ws, error):
        """Handle WebSocket errors"""
        logger.error(f"WebSocket Error: {error}")

    def on_close(self, _ws, close_status_code, close_msg):
        """Handle WebSocket close"""
        logger.warning(f"WebSocket Closed: {close_status_code} - {close_msg}")

    def on_futures_open(self, ws):
        """Handle FUTURES WebSocket open"""
        logger.info("⚡ FUTURES WebSocket Connected!")

        # Subscribe to futures trades and tickers for our symbols
        subscriptions = []
        for symbol in self.futures_symbols.keys():
            subscriptions.append(f"publicTrade.{symbol}")
            subscriptions.append(f"tickers.{symbol}")

        subscribe_message = {
            "op": "subscribe",
            "args": subscriptions
        }

        ws.send(json.dumps(subscribe_message))
        logger.info(f"⚡ FUTURES Subscribed to {len(subscriptions)} topics")

    def start_futures_websocket(self):
        """Start FUTURES WebSocket connection"""
        futures_url = "wss://stream.bybit.com/v5/public/linear"

        self.ws_futures = websocket.WebSocketApp(
            futures_url,
            on_message=self.on_futures_message,
            on_error=self.on_error,
            on_close=self.on_close,
            on_open=self.on_futures_open
        )

        logger.info("⚡ Starting FUTURES WebSocket...")
        sslopt = {"cert_reqs": ssl.CERT_NONE}
        self.ws_futures.run_forever(sslopt=sslopt)

    def print_stats(self):
        """Print current Redis keys stats"""
        while self.running:
            time.sleep(30)  # Every 30 seconds

            bybit_keys = self.redis_client.keys("bybit_futures:*")

            print(f"\n📊 === BYBIT FUTURES REDIS STATUS ===")
            print(f"🔥 Active Keys: {len(bybit_keys)}")

            for key in sorted(bybit_keys):
                data = self.redis_client.hgetall(key)
                if data:
                    symbol = key.split(':')[1]
                    ltp = data.get('ltp', 'N/A')
                    timestamp = data.get('timestamp', 'N/A')[:19]
                    print(f"   {symbol}: ${ltp} | {timestamp}")

            print(f"📅 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("=" * 40)

    def start(self):
        """Start the Bybit Futures Redis client"""
        print("""
        ╔══════════════════════════════════════════════════════════════╗
        ║               🚀 BYBIT FUTURES REDIS CLIENT 🚀              ║
        ║            Format: bybit_futures:BTC (like screenshot)       ║
        ╚══════════════════════════════════════════════════════════════╝
        """)

        if not self.test_redis():
            return

        self.running = True

        print(f"⚡ Tracking Symbols: {', '.join(self.futures_symbols.keys())}")
        print(f"📊 Redis Keys Format: bybit_futures:BTC, bybit_futures:ETH, etc.")
        print(f"📋 Fields: ltp, timestamp, original_symbol")
        print("📡 Starting WebSocket connection...")
        print("=" * 66)

        # Start statistics thread
        stats_thread = threading.Thread(target=self.print_stats)
        stats_thread.daemon = True
        stats_thread.start()

        # Start WebSocket in main thread
        try:
            self.start_futures_websocket()
        except KeyboardInterrupt:
            logger.info("🛑 Stopping client...")
            self.running = False
            if self.ws_futures:
                self.ws_futures.close()

def main():
    client = BybitFuturesRedis()
    client.start()

if __name__ == "__main__":
    main()