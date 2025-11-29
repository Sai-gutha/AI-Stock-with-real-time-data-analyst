# 🚀 Quick Reference Guide

Fast reference for common tasks and commands.

## Installation

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Running the Application

### Dashboard (Recommended)
```bash
python main.py --mode dashboard
```
Access at: `http://localhost:8050`

### Analyze Symbol
```bash
# Stock
python main.py --mode analyze --symbol AAPL --type stock

# Crypto
python main.py --mode analyze --symbol BTC --type crypto
```

### Strategy Simulation
```bash
python main.py --mode simulate
```

## Quick Start Scripts

**Windows:**
```bash
run.bat
```

**Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

## Code Examples

### Collect Market Data

```python
from src.data_collection.market_data import MarketDataCollector

collector = MarketDataCollector()

# Get stock data
df = collector.get_stock_data('AAPL', period='3mo')

# Get crypto data
df = collector.get_crypto_data('BTC', period='3mo')

# Batch collection
data = collector.get_batch_data(['AAPL', 'GOOGL'], 'stock')
```

### Detect Anomalies

```python
from src.models.anomaly_detector import AnomalyDetector

detector = AnomalyDetector(contamination=0.1)

# Train models
detector.train_isolation_forest(df)
detector.train_autoencoder(df, epochs=30)

# Detect anomalies
results = detector.detect_anomalies(df)
anomaly_score = results['anomaly_score'][-1]
```

### Predict Prices

```python
from src.models.predictor import PricePredictor

predictor = PricePredictor(lookback_window=60, prediction_horizon=7)

# Train model
predictor.train(df, epochs=30)

# Make predictions
predictions, confidence = predictor.predict(df)
```

### Analyze Sentiment

```python
from src.sentiment.sentiment_analyzer import SentimentAnalyzer

analyzer = SentimentAnalyzer(twitter_config, reddit_config)

# Get comprehensive sentiment
sentiment = analyzer.get_comprehensive_sentiment('AAPL', 'stock')
overall_sentiment = sentiment['overall_sentiment']
```

### Manage Portfolio

```python
from src.agent.market_agent import MarketAgent

agent = MarketAgent(risk_threshold=0.7)

# Create portfolio
portfolio = agent.create_portfolio("My Portfolio", 10000)

# Add position
agent.add_position("My Portfolio", "AAPL", "stock", 10, 150.00)

# Update prices
agent.update_prices("My Portfolio", {"AAPL": 178.50})

# Get summary
summary = agent.get_portfolio_summary("My Portfolio")
```

### Simulate Strategy

```python
# Collect data
market_data = collector.get_batch_data(['AAPL', 'GOOGL'], 'stock')

# Simulate
result = agent.simulate_strategy('momentum', market_data, 10000)

print(f"Return: {result['total_return']:.2f}%")
print(f"Sharpe: {result['sharpe_ratio']:.2f}")
```

## Configuration

### Edit config.py

```python
# Symbols to monitor
STOCK_SYMBOLS = ['AAPL', 'GOOGL', 'MSFT', 'TSLA']
CRYPTO_SYMBOLS = ['BTC', 'ETH', 'BNB', 'SOL']

# Model settings
LOOKBACK_PERIOD = 60
PREDICTION_HORIZON = 7
ANOMALY_CONTAMINATION = 0.1

# Dashboard
DASH_PORT = 8050
UPDATE_INTERVAL = 300  # seconds
```

### Environment Variables (.env)

```env
COINMARKETCAP_API_KEY=your_key
TWITTER_API_KEY=your_key
TWITTER_API_SECRET=your_secret
TWITTER_ACCESS_TOKEN=your_token
TWITTER_ACCESS_SECRET=your_secret
REDDIT_CLIENT_ID=your_id
REDDIT_CLIENT_SECRET=your_secret
```

## Common Commands

### Check Installation
```bash
python -c "import tensorflow; import pandas; import dash; print('All good!')"
```

### Run Examples
```bash
python example_usage.py
```

### View Logs
```bash
# Windows
type logs\market_analyst_*.log

# Linux/Mac
cat logs/market_analyst_*.log
```

### Clear Cache
```bash
# Remove models
rm -rf models/

# Remove logs
rm -rf logs/
```

## Keyboard Shortcuts (Dashboard)

- `Ctrl+R`: Refresh data
- `F11`: Full screen
- `Ctrl+F`: Find symbol
- `Esc`: Exit full screen

## API Rate Limits

| Service | Free Tier | Rate Limit |
|---------|-----------|------------|
| Yahoo Finance | Unlimited | ~2000/hour |
| CoinMarketCap | 10K/month | 333/day |
| Twitter | Limited | Varies |
| Reddit | Unlimited | 60/minute |

## Troubleshooting

### Import Errors
```bash
pip install --upgrade -r requirements.txt
```

### Port Already in Use
```bash
# Change port in config.py
DASH_PORT = 8051
```

### API Errors
- Check API keys in `.env`
- Verify internet connection
- Check rate limits

### Memory Issues
- Reduce `LOOKBACK_PERIOD`
- Analyze fewer symbols
- Close other applications

## Performance Tips

### Faster Training
```python
# Reduce epochs
detector.train_autoencoder(df, epochs=20)
predictor.train(df, epochs=20)
```

### Use GPU
```bash
pip install tensorflow-gpu
```

### Cache Data
```python
# Save data
df.to_csv('cache/AAPL.csv')

# Load data
df = pd.read_csv('cache/AAPL.csv', index_col=0, parse_dates=True)
```

## Useful Utilities

### Format Numbers
```python
from utils import format_currency, format_percentage, format_large_number

print(format_currency(1234.56))  # $1,234.56
print(format_percentage(12.34))  # 12.34%
print(format_large_number(1234567))  # 1.23M
```

### Calculate Metrics
```python
from utils import (
    calculate_sharpe_ratio,
    calculate_max_drawdown,
    calculate_volatility
)

sharpe = calculate_sharpe_ratio(returns)
max_dd = calculate_max_drawdown(prices)
vol = calculate_volatility(returns)
```

### Generate Report
```python
from utils import generate_report

report = generate_report('AAPL', {
    'price': 178.50,
    'price_change': 2.34,
    'anomaly_score': 0.23,
    'sentiment': 0.35
})
print(report)
```

### Trading Signals
```python
from utils import create_trading_signal

signal, confidence = create_trading_signal(
    rsi=45,
    macd=0.5,
    sentiment=0.3,
    anomaly_score=0.2
)
print(f"{signal} with {confidence:.0%} confidence")
```

## File Structure

```
AI-Stock real time prediction/
├── main.py              # Main entry point
├── config.py            # Configuration
├── requirements.txt     # Dependencies
├── .env                 # API keys (create from .env.example)
├── src/
│   ├── data_collection/ # Data APIs
│   ├── models/          # ML models
│   ├── sentiment/       # Sentiment analysis
│   ├── agent/           # Portfolio & strategies
│   └── dashboard/       # Web interface
├── logs/                # Application logs
└── models/              # Saved models
```

## Default Symbols

**Stocks:**
- AAPL (Apple)
- GOOGL (Google)
- MSFT (Microsoft)
- TSLA (Tesla)
- AMZN (Amazon)
- NVDA (NVIDIA)
- META (Meta)

**Crypto:**
- BTC (Bitcoin)
- ETH (Ethereum)
- BNB (Binance Coin)
- SOL (Solana)
- ADA (Cardano)
- XRP (Ripple)
- DOGE (Dogecoin)

## Interpretation Guide

### Anomaly Score
- 0.0-0.3: Normal ✅
- 0.3-0.5: Slightly unusual ⚠️
- 0.5-0.7: Anomaly detected 🚨
- 0.7-1.0: High anomaly 🔴

### Sentiment Score
- > +0.3: Very bullish 🚀
- +0.1 to +0.3: Bullish 📈
- -0.1 to +0.1: Neutral ➡️
- -0.3 to -0.1: Bearish 📉
- < -0.3: Very bearish 💥

### RSI
- > 70: Overbought 🔴
- 50-70: Bullish 📈
- 30-50: Bearish 📉
- < 30: Oversold 🟢

### Prediction Confidence
- > 70%: High confidence ✅
- 50-70%: Moderate confidence ⚠️
- < 50%: Low confidence ❌

## Support

- **Documentation:** README.md, SETUP_GUIDE.md, FEATURES.md
- **Examples:** example_usage.py
- **Issues:** Check logs/ directory
- **Updates:** `pip install --upgrade -r requirements.txt`

---

**Quick tip:** Start with the dashboard mode to explore all features interactively!

```bash
python main.py --mode dashboard
```

