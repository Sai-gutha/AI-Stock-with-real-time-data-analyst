"""Test if all required imports work"""
print("Testing imports...")

try:
    print("1. Testing loguru...")
    from loguru import logger
    print("   ✓ loguru OK")
except Exception as e:
    print(f"   ✗ loguru failed: {e}")

try:
    print("2. Testing config...")
    from config import Config
    print("   ✓ config OK")
except Exception as e:
    print(f"   ✗ config failed: {e}")

try:
    print("3. Testing data collection...")
    from src.data_collection.market_data import MarketDataCollector
    print("   ✓ data collection OK")
except Exception as e:
    print(f"   ✗ data collection failed: {e}")

try:
    print("4. Testing models...")
    from src.models.anomaly_detector import AnomalyDetector
    print("   ✓ models OK (note: TensorFlow not installed yet)")
except Exception as e:
    print(f"   ✗ models failed: {e}")

try:
    print("5. Testing sentiment...")
    from src.sentiment.sentiment_analyzer import SentimentAnalyzer
    print("   ✓ sentiment OK")
except Exception as e:
    print(f"   ✗ sentiment failed: {e}")

try:
    print("6. Testing agent...")
    from src.agent.market_agent import MarketAgent
    print("   ✓ agent OK")
except Exception as e:
    print(f"   ✗ agent failed: {e}")

try:
    print("7. Testing dashboard...")
    from src.dashboard.app import run_dashboard
    print("   ✓ dashboard OK")
except Exception as e:
    print(f"   ✗ dashboard failed: {e}")

print("\nAll imports tested!")

