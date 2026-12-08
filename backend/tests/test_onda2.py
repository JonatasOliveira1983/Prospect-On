import os
import sys

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from src.engine.market_intelligence_service import compute_price_statistics


def test_price_statistics_with_outliers():
    # 8 amostras com outliers nas pontas (1000 e 900000)
    values = [1000.0, 48000.0, 50000.0, 52000.0, 51000.0, 49000.0, 53000.0, 900000.0]
    stats = compute_price_statistics(values, estimated_value=55000.0)
    assert stats["sample_size"] == 8
    assert stats["min"] == 48000.0
    assert stats["max"] == 53000.0
    assert stats["median"] == 50500.0
    assert stats["recommended_target"] <= 55000.0 * 0.95


def test_price_statistics_empty():
    stats = compute_price_statistics([], estimated_value=100000.0)
    assert stats["sample_size"] == 0
    assert stats["recommended_target"] == 88000.0
