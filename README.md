# 🤖 AI-Driven Stock & Crypto Analyst

An intelligent real-time market monitoring system with anomaly detection, sentiment analysis, and predictive analytics for stocks and cryptocurrencies.

## 🌟 Features

### 1. **Real-time Data Collection**
- Yahoo Finance integration for stock data
- Binance/CCXT for cryptocurrency data
- CoinMarketCap API for additional crypto metrics
- Automatic technical indicator calculation (RSI, MACD, Bollinger Bands, etc.)

### 2. **Advanced Anomaly Detection**
- **Isolation Forest**: Statistical anomaly detection
- **LSTM Autoencoder**: Deep learning-based pattern recognition
- Combined detection for higher accuracy
- Real-time anomaly scoring

### 3. **Sentiment Analysis**
- Twitter sentiment tracking
- Reddit community analysis
- News sentiment aggregation
- Multi-source sentiment fusion

### 4. **Intelligent Agent Functions**
- Portfolio tracking and management
- Strategy simulation (Momentum, Mean Reversion, Breakout)
- Risk metrics calculation
- Automated alert generation

### 5. **Price Prediction**
- LSTM neural networks for time series forecasting
- 7-day price predictions
- Confidence scoring
- Historical accuracy tracking

### 6. **Interactive Dashboard**
- Real-time price charts with anomaly markers
- Technical indicator visualizations
- Sentiment analysis displays
- Prediction charts
- Risk alerts panel
- Auto-refresh capability

## 🚀 Quick Start

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd "AI-Stock real time prediction"
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure API keys**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

### Usage

#### 1. Launch Interactive Dashboard (Recommended)
```bash
python main.py --mode dashboard
```
Then open your browser to `http://localhost:8050`

#### 2. Analyze Specific Symbol
```bash
# Analyze a stock
python main.py --mode analyze --symbol AAPL --type stock

# Analyze a cryptocurrency
python main.py --mode analyze --symbol BTC --type crypto
```

#### 3. Run Strategy Simulations
```bash
python main.py --mode simulate
```

## 📊 Example Output

```
============================================================
Analyzing AAPL (STOCK)
============================================================

📊 Collecting market data...
✓ Collected 90 data points

💰 Current Price: $178.45
📈 24h Change: +2.34%
📊 Volume: 52,847,392

🔍 Detecting anomalies...
✓ Anomaly Score: 0.23
✓ No significant anomalies detected

🔮 Generating price predictions...
✓ Prediction Confidence: 72.3%
📊 7-day forecast:
   Day 1: $179.23 (+0.44%)
   Day 2: $180.12 (+0.94%)
   Day 3: $181.45 (+1.68%)
   ...

💭 Analyzing market sentiment...
✓ Overall Sentiment: +0.35 (BULLISH)
   Twitter: +0.42 (1500 samples)
   Reddit: +0.28 (800 samples)

💡 AI Insights:
   • 📊 Volume on AAPL up 22% above average
   • 😊 Strong positive sentiment. Market mood is bullish.
   • 🔮 Model predicts 3.2% increase over next 7 days.

============================================================
```

## 🏗️ Project Structure

```
AI-Stock real time prediction/
├── config.py                 # Configuration settings
├── main.py                   # Main application entry point
├── requirements.txt          # Python dependencies
├── .env.example             # Environment variables template
├── README.md                # This file
│
├── src/
│   ├── data_collection/
│   │   └── market_data.py   # Data collection from APIs
│   │
│   ├── models/
│   │   ├── anomaly_detector.py  # Anomaly detection models
│   │   └── predictor.py         # Price prediction models
│   │
│   ├── sentiment/
│   │   └── sentiment_analyzer.py  # Sentiment analysis
│   │
│   ├── agent/
│   │   └── market_agent.py      # Portfolio & strategy agent
│   │
│   └── dashboard/
│       └── app.py               # Interactive dashboard
│
└── logs/                    # Application logs
```

## 🔧 Configuration

Edit `config.py` or `.env` to customize:

- **API Keys**: CoinMarketCap, Twitter, Reddit
- **Symbols**: Stock and crypto symbols to monitor
- **Model Parameters**: Lookback periods, thresholds
- **Dashboard Settings**: Host, port, update intervals

## 📈 Models & Algorithms

### Anomaly Detection
1. **Isolation Forest**
   - Unsupervised learning
   - Detects outliers in high-dimensional data
   - Fast and efficient

2. **LSTM Autoencoder**
   - Deep learning approach
   - Learns normal patterns
   - Detects deviations from learned patterns

### Price Prediction
- **LSTM Neural Network**
  - 3-layer LSTM architecture
  - 60-day lookback window
  - 7-day prediction horizon
  - Dropout for regularization

### Sentiment Analysis
- **VADER** (Valence Aware Dictionary)
- **TextBlob** polarity analysis
- Combined scoring system

## 🎯 Use Cases

1. **Day Trading**: Real-time anomaly alerts for quick decisions
2. **Portfolio Management**: Track multiple assets with risk metrics
3. **Strategy Development**: Backtest strategies with simulation
4. **Market Research**: Analyze sentiment trends
5. **Risk Management**: Early warning system for unusual market behavior

## 🔒 Security Notes

- Never commit `.env` file with real API keys
- Use read-only API keys when possible
- Implement rate limiting for API calls
- Store sensitive data securely

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

This project is for educational purposes. Use at your own risk. Not financial advice.

## ⚠️ Disclaimer

This tool is for informational purposes only. It does not constitute financial advice. Always do your own research and consult with financial advisors before making investment decisions.

## 🙏 Acknowledgments

- Yahoo Finance for market data
- CoinMarketCap for crypto metrics
- Binance for cryptocurrency data
- Open source ML/AI community

## 📧 Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Built with ❤️ using Python, TensorFlow, Dash, and modern ML techniques**

