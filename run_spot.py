#!/usr/bin/env python3
"""
SINGLE COMMAND FOR BYBIT SPOT
Run: python run_spot.py
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'bybit_spot'))

from bybit_spot.main import BybitSpotRobust

if __name__ == "__main__":
    print("🔵 Starting Bybit SPOT Client...")
    client = BybitSpotRobust()
    client.start()