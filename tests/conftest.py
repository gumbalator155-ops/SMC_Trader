"""Pytest configuration and fixtures."""

import sys
from unittest.mock import MagicMock

# Mock MetaTrader5 for non-Windows environments
try:
    import MetaTrader5
except ImportError:
    mock_mt5 = MagicMock()
    # Define some common constants used in the code
    mock_mt5.TIMEFRAME_M1 = 1
    mock_mt5.TIMEFRAME_M5 = 2
    mock_mt5.TIMEFRAME_M15 = 3
    mock_mt5.TIMEFRAME_M30 = 4
    mock_mt5.TIMEFRAME_H1 = 5
    mock_mt5.TIMEFRAME_H4 = 6
    mock_mt5.TIMEFRAME_D1 = 7
    mock_mt5.COPY_TICKS_ALL = 0
    
    sys.modules["MetaTrader5"] = mock_mt5
