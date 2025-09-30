#!/usr/bin/env python3
"""
SINGLE COMMAND FOR BYBIT FUTURES
Run: python run_futures.py
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'bybit_futures'))

from bybit_futures.main import BybitFuturesRedis

if __name__ == "__main__":
    print("⚡ Starting Bybit FUTURES Client...")
    client = BybitFuturesRedis()
    client.start()