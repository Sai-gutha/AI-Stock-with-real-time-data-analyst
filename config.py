"""
Configuration settings for the AI Stock and Crypto Analyst
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    COINMARKETCAP_API_KEY = os.getenv('COINMARKETCAP_API_KEY', '')
    TWITTER_API_KEY = os.getenv('TWITTER_API_KEY', '')
    TWITTER_API_SECRET = os.getenv('TWITTER_API_SECRET', '')
    TWITTER_ACCESS_TOKEN = os.getenv('TWITTER_ACCESS_TOKEN', '')
    TWITTER_ACCESS_SECRET = os.getenv('TWITTER_ACCESS_SECRET', '')
    REDDIT_CLIENT_ID = os.getenv('REDDIT_CLIENT_ID', '')
    REDDIT_CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET', '')
    REDDIT_USER_AGENT = os.getenv('REDDIT_USER_AGENT', 'MarketAnalyst/1.0')
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///market_data.db')
    
    # Alert Settings
    ALERT_EMAIL = os.getenv('ALERT_EMAIL', '')
    RISK_THRESHOLD = float(os.getenv('RISK_THRESHOLD', 0.7))
    ANOMALY_THRESHOLD = float(os.getenv('ANOMALY_THRESHOLD', 0.3))
    UPDATE_INTERVAL = int(os.getenv('UPDATE_INTERVAL', 300))  # seconds
    
    # Market Settings
    STOCK_SYMBOLS = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'NVDA', 'META']
    CRYPTO_SYMBOLS = ['BTC', 'ETH', 'BNB', 'SOL', 'ADA', 'XRP', 'DOGE']
    
    # Model Settings
    LOOKBACK_PERIOD = 60  # days
    PREDICTION_HORIZON = 7  # days
    ANOMALY_CONTAMINATION = 0.1
    
    # Dashboard
    DASH_HOST = '0.0.0.0'
    DASH_PORT = 8050
    DASH_DEBUG = True

