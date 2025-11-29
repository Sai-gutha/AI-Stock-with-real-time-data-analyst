# 🚀 Setup Guide

Complete setup instructions for the AI-Driven Stock & Crypto Analyst.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Internet connection for API access

## Step-by-Step Installation

### 1. Clone or Download the Project

```bash
cd "AI-Stock real time prediction"
```

### 2. Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** Some packages may require additional system dependencies:

**For TA-Lib (Optional but recommended):**

- **Windows:** Download wheel from [here](https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib)
- **Linux:** `sudo apt-get install ta-lib`
- **Mac:** `brew install ta-lib`

If TA-Lib installation fails, the system will work without it using alternative implementations.

### 4. Configure API Keys

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your API keys:

```env
# CoinMarketCap (for crypto data)
COINMARKETCAP_API_KEY=your_key_here

# Twitter (for sentiment analysis)
TWITTER_API_KEY=your_key_here
TWITTER_API_SECRET=your_secret_here
TWITTER_ACCESS_TOKEN=your_token_here
TWITTER_ACCESS_SECRET=your_secret_here

# Reddit (for sentiment analysis)
REDDIT_CLIENT_ID=your_id_here
REDDIT_CLIENT_SECRET=your_secret_here
REDDIT_USER_AGENT=MarketAnalyst/1.0
```

### 5. Get API Keys (Optional but Recommended)

#### CoinMarketCap API
1. Visit [CoinMarketCap API](https://coinmarketcap.com/api/)
2. Sign up for a free account
3. Get your API key from the dashboard
4. Free tier: 10,000 calls/month

#### Twitter API
1. Visit [Twitter Developer Portal](https://developer.twitter.com/)
2. Create a new app
3. Generate API keys and tokens
4. Note: Twitter API access may require approval

#### Reddit API
1. Visit [Reddit Apps](https://www.reddit.com/prefs/apps)
2. Create a new app (script type)
3. Note the client ID and secret

**Note:** The system can work without API keys, but with limited functionality:
- Stock data will work (Yahoo Finance doesn't require keys)
- Crypto data will be limited
- Sentiment analysis will be limited to text analysis without social media data

## Quick Start

### Option 1: Use Quick Start Scripts

**Windows:**
```bash
run.bat
```

**Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

### Option 2: Manual Start

**Launch Dashboard:**
```bash
python main.py --mode dashboard
```

**Analyze Specific Symbol:**
```bash
python main.py --mode analyze --symbol AAPL --type stock
```

**Run Strategy Simulation:**
```bash
python main.py --mode simulate
```

## Verify Installation

Run the example scripts to verify everything is working:

```bash
python example_usage.py
```

This will run through all major features and help identify any issues.

## Common Issues and Solutions

### Issue 1: Module Not Found Errors

**Solution:**
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Issue 2: TensorFlow Installation Issues

**Solution:**
- For Windows: Ensure you have Visual C++ redistributables installed
- For Mac M1/M2: Use `tensorflow-macos` instead
- Alternative: Use `tensorflow-cpu` for CPU-only version

### Issue 3: TA-Lib Installation Fails

**Solution:**
The system will work without TA-Lib. Technical indicators are calculated using pandas and numpy as fallback.

### Issue 4: Port 8050 Already in Use

**Solution:**
Edit `config.py` and change `DASH_PORT` to a different port (e.g., 8051).

### Issue 5: API Rate Limits

**Solution:**
- Increase `UPDATE_INTERVAL` in `config.py`
- Use fewer symbols in `STOCK_SYMBOLS` and `CRYPTO_SYMBOLS`
- Upgrade to paid API tiers if needed

## Performance Optimization

### For Faster Training

1. Reduce epochs in model training:
```python
# In config.py or when calling
detector.train_autoencoder(df, epochs=20)  # Instead of 50
```

2. Use GPU acceleration:
```bash
pip install tensorflow-gpu
```

### For Lower Memory Usage

1. Reduce lookback periods:
```python
# In config.py
LOOKBACK_PERIOD = 30  # Instead of 60
```

2. Analyze fewer symbols at once

## Directory Structure After Setup

```
AI-Stock real time prediction/
├── venv/                    # Virtual environment
├── logs/                    # Application logs (auto-created)
├── models/                  # Trained models (auto-created)
├── src/                     # Source code
├── config.py               # Configuration
├── main.py                 # Main application
├── requirements.txt        # Dependencies
├── .env                    # Your API keys (don't commit!)
└── README.md              # Documentation
```

## Next Steps

1. **Customize Configuration:**
   - Edit `config.py` to add your preferred symbols
   - Adjust risk thresholds and update intervals

2. **Explore Examples:**
   - Run `example_usage.py` to see various features
   - Check the code to understand how to use each component

3. **Launch Dashboard:**
   - Start the dashboard and explore the interface
   - Try different symbols and timeframes

4. **Read Documentation:**
   - Check `README.md` for feature details
   - Review code comments for implementation details

## Getting Help

If you encounter issues:

1. Check this guide for common solutions
2. Review error messages in the console
3. Check log files in the `logs/` directory
4. Ensure all API keys are correctly configured
5. Verify internet connection for API access

## Security Reminders

- Never commit `.env` file with real API keys
- Use read-only API keys when possible
- Keep your API keys secure
- Don't share your API keys publicly

## Updates and Maintenance

To update dependencies:
```bash
pip install --upgrade -r requirements.txt
```

To check for issues:
```bash
python -m pip check
```

---

**You're all set! Enjoy using the AI-Driven Stock & Crypto Analyst! 🚀**

