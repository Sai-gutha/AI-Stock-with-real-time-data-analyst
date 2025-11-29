# 📋 Features Documentation

Detailed documentation of all features in the AI-Driven Stock & Crypto Analyst.

## Table of Contents

1. [Data Collection](#data-collection)
2. [Anomaly Detection](#anomaly-detection)
3. [Price Prediction](#price-prediction)
4. [Sentiment Analysis](#sentiment-analysis)
5. [Portfolio Management](#portfolio-management)
6. [Strategy Simulation](#strategy-simulation)
7. [Interactive Dashboard](#interactive-dashboard)

---

## Data Collection

### Stock Data (Yahoo Finance)

**Features:**
- Real-time and historical stock data
- OHLCV (Open, High, Low, Close, Volume)
- Automatic technical indicator calculation
- Support for multiple timeframes

**Supported Indicators:**
- Moving Averages (SMA, EMA)
- MACD (Moving Average Convergence Divergence)
- RSI (Relative Strength Index)
- Bollinger Bands
- Volume indicators
- Volatility metrics

**Usage:**
```python
from src.data_collection.market_data import MarketDataCollector

collector = MarketDataCollector()
df = collector.get_stock_data('AAPL', period='3mo', interval='1d')
```

### Cryptocurrency Data (Binance/CCXT)

**Features:**
- Real-time crypto prices
- Multiple exchange support
- Trading pair data
- Volume and market cap information

**Usage:**
```python
df = collector.get_crypto_data('BTC', period='3mo')
metrics = collector.get_crypto_metrics('BTC')
```

---

## Anomaly Detection

### Isolation Forest

**How it works:**
- Unsupervised machine learning algorithm
- Isolates anomalies by randomly selecting features
- Effective for high-dimensional data
- Fast and efficient

**Use cases:**
- Detecting unusual price movements
- Identifying market manipulation
- Finding trading opportunities
- Risk management

**Configuration:**
```python
detector = AnomalyDetector(
    contamination=0.1,  # Expected % of anomalies
    lookback_window=10
)
```

### LSTM Autoencoder

**How it works:**
- Deep learning approach
- Learns normal market patterns
- Detects deviations from learned behavior
- Captures temporal dependencies

**Architecture:**
- Encoder: 2 LSTM layers (64→32 units)
- Decoder: 2 LSTM layers (32→64 units)
- Reconstruction error as anomaly score

**Use cases:**
- Complex pattern recognition
- Time series anomaly detection
- Predictive maintenance of portfolios
- Early warning system

**Training:**
```python
detector.train_autoencoder(df, epochs=50, batch_size=32)
results = detector.detect_anomalies(df)
```

### Combined Detection

**Features:**
- Uses both methods for higher accuracy
- Anomaly score (0-1 scale)
- Confidence levels
- Historical anomaly tracking

**Interpretation:**
- Score < 0.3: Normal behavior
- Score 0.3-0.5: Slightly unusual
- Score 0.5-0.7: Anomaly detected
- Score > 0.7: High anomaly

---

## Price Prediction

### LSTM Neural Network

**Architecture:**
- 3 LSTM layers (128→64→32 units)
- Dropout layers for regularization
- Dense output layer for predictions
- Adam optimizer

**Features:**
- Multi-day forecasting (default: 7 days)
- Confidence scoring
- Prediction intervals
- Historical accuracy tracking

**How it works:**
1. Uses 60-day lookback window
2. Learns patterns from historical data
3. Predicts future prices
4. Calculates confidence based on volatility

**Usage:**
```python
predictor = PricePredictor(
    lookback_window=60,
    prediction_horizon=7
)
predictor.train(df, epochs=50)
predictions, confidence = predictor.predict(df)
```

**Confidence Interpretation:**
- > 70%: High confidence
- 50-70%: Moderate confidence
- < 50%: Low confidence (high volatility)

---

## Sentiment Analysis

### Text Analysis

**Methods:**
1. **VADER Sentiment**
   - Specialized for social media
   - Handles emojis and slang
   - Compound score (-1 to +1)

2. **TextBlob**
   - Polarity analysis
   - Subjectivity scoring
   - Natural language processing

**Combined Scoring:**
- Averages multiple methods
- More robust than single method
- Reduces false signals

### Social Media Analysis

**Twitter Integration:**
- Real-time tweet collection
- Hashtag and mention tracking
- Sentiment aggregation
- Volume analysis

**Reddit Integration:**
- Subreddit monitoring (r/wallstreetbets, r/cryptocurrency)
- Post and comment analysis
- Community sentiment
- Trend detection

**News Analysis:**
- Financial news sentiment
- Multiple source aggregation
- Event detection
- Impact assessment

**Usage:**
```python
analyzer = SentimentAnalyzer(twitter_config, reddit_config)
sentiment = analyzer.get_comprehensive_sentiment('AAPL', 'stock')
```

**Interpretation:**
- > +0.1: Bullish sentiment
- -0.1 to +0.1: Neutral
- < -0.1: Bearish sentiment

---

## Portfolio Management

### Portfolio Tracking

**Features:**
- Multi-asset portfolios
- Real-time position tracking
- Profit/Loss calculation
- Transaction history
- Performance metrics

**Metrics Tracked:**
- Total value
- Cash balance
- Invested amount
- P&L ($ and %)
- Individual position performance

**Usage:**
```python
agent = MarketAgent()
portfolio = agent.create_portfolio("My Portfolio", 10000)
agent.add_position("My Portfolio", "AAPL", "stock", 10, 150.00)
```

### Risk Management

**Risk Metrics:**
- Portfolio volatility
- Value at Risk (VaR)
- Maximum drawdown
- Sharpe ratio
- Position concentration

**Risk Levels:**
- Low: < 30% risk score
- Medium: 30-70% risk score
- High: > 70% risk score

**Alerts:**
- Anomaly alerts
- Sentiment warnings
- Loss alerts (> 10%)
- Volatility alerts
- Concentration warnings

---

## Strategy Simulation

### Momentum Strategy

**Logic:**
- Buy when price > SMA_20
- Sell when price < SMA_20
- Trend following approach

**Best for:**
- Trending markets
- Strong directional moves
- Low volatility periods

### Mean Reversion Strategy

**Logic:**
- Buy when price < Lower Bollinger Band
- Sell when price > Upper Bollinger Band
- Assumes reversion to mean

**Best for:**
- Range-bound markets
- High volatility
- Established support/resistance

### Breakout Strategy

**Logic:**
- Buy on high volume + price increase
- Stop loss at -5%
- Momentum confirmation

**Best for:**
- Volatile markets
- News-driven events
- Technical breakouts

### Simulation Features

**Metrics Calculated:**
- Total return
- Sharpe ratio
- Maximum drawdown
- Win rate
- Number of trades
- Average trade duration

**Usage:**
```python
market_data = collector.get_batch_data(['AAPL', 'GOOGL'], 'stock')
result = agent.simulate_strategy('momentum', market_data, 10000)
```

---

## Interactive Dashboard

### Features

**Real-time Monitoring:**
- Auto-refresh every 5 minutes (configurable)
- Live price updates
- Dynamic charts
- Alert notifications

**Visualizations:**

1. **Price Chart**
   - Candlestick chart
   - Moving averages overlay
   - Anomaly markers
   - Volume bars

2. **Technical Indicators**
   - RSI with overbought/oversold lines
   - MACD histogram
   - Bollinger Bands
   - Custom indicators

3. **Sentiment Chart**
   - Multi-source sentiment
   - Historical trends
   - Volume indicators
   - Classification

4. **Prediction Chart**
   - Historical prices
   - Future predictions
   - Confidence intervals
   - Trend lines

5. **Anomaly Chart**
   - Anomaly scores over time
   - Threshold lines
   - Alert markers
   - Pattern visualization

**Panels:**

1. **Market Overview**
   - Current price
   - 24h change
   - Volume
   - Key indicators
   - Last update time

2. **Alerts Panel**
   - Real-time alerts
   - Severity levels
   - Timestamps
   - Action recommendations

3. **Asset Selector**
   - Stock symbols
   - Crypto symbols
   - Quick switching
   - Favorites

### Customization

**Theme:**
- Dark mode (Cyborg theme)
- Professional appearance
- High contrast for readability

**Layout:**
- Responsive design
- Mobile-friendly
- Collapsible panels
- Full-screen charts

**Configuration:**
```python
# In config.py
DASH_HOST = '0.0.0.0'
DASH_PORT = 8050
UPDATE_INTERVAL = 300  # seconds
```

---

## Integration Examples

### Complete Analysis Workflow

```python
# 1. Collect data
collector = MarketDataCollector()
df = collector.get_stock_data('AAPL', period='3mo')

# 2. Detect anomalies
detector = AnomalyDetector()
detector.train_isolation_forest(df)
detector.train_autoencoder(df)
anomalies = detector.detect_anomalies(df)

# 3. Make predictions
predictor = PricePredictor()
predictor.train(df)
predictions, confidence = predictor.predict(df)

# 4. Analyze sentiment
analyzer = SentimentAnalyzer()
sentiment = analyzer.get_comprehensive_sentiment('AAPL', 'stock')

# 5. Generate insights
agent = MarketAgent()
alerts = agent.generate_alerts('portfolio', {
    'AAPL': df
}, {
    'AAPL': anomalies
}, {
    'AAPL': sentiment
})
```

### Custom Strategy Development

```python
# Create custom strategy
def custom_strategy(df):
    signals = []
    for i in range(len(df)):
        rsi = df['RSI'].iloc[i]
        macd = df['MACD'].iloc[i]
        
        if rsi < 30 and macd > 0:
            signals.append(1)  # Buy
        elif rsi > 70 and macd < 0:
            signals.append(-1)  # Sell
        else:
            signals.append(0)  # Hold
    
    return signals

# Backtest
from utils import backtest_strategy
results = backtest_strategy(df, custom_strategy(df))
```

---

## Performance Considerations

### Optimization Tips

1. **Data Collection:**
   - Cache frequently accessed data
   - Use appropriate timeframes
   - Batch requests when possible

2. **Model Training:**
   - Use GPU acceleration
   - Reduce epochs for faster training
   - Save trained models

3. **Dashboard:**
   - Increase update interval
   - Limit number of symbols
   - Use efficient queries

### Resource Usage

**Memory:**
- Base: ~500MB
- With models: ~2GB
- With dashboard: ~3GB

**CPU:**
- Data collection: Low
- Model training: High
- Dashboard: Medium

**Network:**
- API calls: ~100 per hour
- Dashboard updates: Minimal

---

## Future Enhancements

Planned features:
- More ML models (XGBoost, Random Forest)
- Additional data sources
- Advanced portfolio optimization
- Automated trading integration
- Mobile app
- Email/SMS alerts
- Cloud deployment options

---

**For more information, see README.md and SETUP_GUIDE.md**

