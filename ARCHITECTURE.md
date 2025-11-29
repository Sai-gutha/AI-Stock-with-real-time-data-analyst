# 🏗️ System Architecture

## Overview

The AI-Driven Stock & Crypto Analyst is built with a modular architecture that separates concerns and enables easy maintenance and extension.

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                            │
├─────────────────────────────────────────────────────────────────┤
│  Dashboard (Dash/Plotly)  │  CLI (main.py)  │  API (Future)    │
└─────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                     APPLICATION LAYER                            │
├─────────────────────────────────────────────────────────────────┤
│                      Market Agent                                │
│  • Portfolio Management    • Strategy Simulation                │
│  • Risk Analysis          • Alert Generation                    │
└─────────────────────────────────────────────────────────────────┘
                                  │
                    ┌─────────────┼─────────────┐
                    ▼             ▼             ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│   ML Models  │ │   Sentiment  │ │ Data Collection│
├──────────────┤ ├──────────────┤ ├──────────────┤
│ • Anomaly    │ │ • Twitter    │ │ • Yahoo Fin  │
│   Detection  │ │ • Reddit     │ │ • Binance    │
│ • Price      │ │ • News       │ │ • CMC        │
│   Prediction │ │ • TextBlob   │ │ • Technical  │
└──────────────┘ └──────────────┘ └──────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                       DATA SOURCES                               │
├─────────────────────────────────────────────────────────────────┤
│  Yahoo Finance  │  Binance  │  CoinMarketCap  │  Social Media  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Details

### 1. Data Collection Layer

**Purpose:** Fetch and process market data from various sources

**Components:**
- `MarketDataCollector` class
- Yahoo Finance integration
- Binance/CCXT integration
- CoinMarketCap API
- Technical indicator calculation

**Flow:**
```
API Request → Data Fetch → Data Cleaning → 
Technical Indicators → Structured DataFrame → Cache
```

**Key Features:**
- Automatic retry on failure
- Rate limiting
- Data validation
- Technical indicator calculation
- Batch processing

---

### 2. Machine Learning Layer

#### A. Anomaly Detection

**Purpose:** Detect unusual market behavior

**Components:**
- Isolation Forest (Scikit-learn)
- LSTM Autoencoder (TensorFlow/Keras)
- Combined detection logic

**Architecture:**

```
Input Data (OHLCV + Indicators)
         │
         ▼
    ┌────────────────┐
    │  Preprocessing │
    │  • Scaling     │
    │  • Sequencing  │
    └────────────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌─────────┐ ┌──────────────┐
│Isolation│ │LSTM Autoenc. │
│ Forest  │ │ Encoder      │
│         │ │   ↓          │
│         │ │ Bottleneck   │
│         │ │   ↓          │
│         │ │ Decoder      │
└─────────┘ └──────────────┘
    │              │
    └──────┬───────┘
           ▼
    ┌─────────────┐
    │  Combined   │
    │  Detection  │
    └─────────────┘
           │
           ▼
    Anomaly Score (0-1)
```

**LSTM Autoencoder Details:**
```
Input: (batch, 10, features)
    ↓
LSTM(64) + Dropout(0.2)
    ↓
LSTM(32) + Dropout(0.2)
    ↓
RepeatVector(10)
    ↓
LSTM(32) + Dropout(0.2)
    ↓
LSTM(64) + Dropout(0.2)
    ↓
TimeDistributed(Dense(features))
    ↓
Output: (batch, 10, features)

Loss: MSE (Reconstruction Error)
```

#### B. Price Prediction

**Purpose:** Forecast future prices

**Architecture:**

```
Historical Prices (60 days)
         │
         ▼
    ┌────────────────┐
    │  Preprocessing │
    │  • Scaling     │
    │  • Windowing   │
    └────────────────┘
         │
         ▼
    ┌────────────────┐
    │  LSTM(128)     │
    │  Dropout(0.2)  │
    └────────────────┘
         │
         ▼
    ┌────────────────┐
    │  LSTM(64)      │
    │  Dropout(0.2)  │
    └────────────────┘
         │
         ▼
    ┌────────────────┐
    │  LSTM(32)      │
    │  Dropout(0.2)  │
    └────────────────┘
         │
         ▼
    ┌────────────────┐
    │  Dense(7)      │
    └────────────────┘
         │
         ▼
    7-Day Predictions
```

---

### 3. Sentiment Analysis Layer

**Purpose:** Analyze market sentiment from multiple sources

**Flow:**

```
┌──────────┐  ┌──────────┐  ┌──────────┐
│ Twitter  │  │  Reddit  │  │   News   │
└────┬─────┘  └────┬─────┘  └────┬─────┘
     │             │             │
     └─────────────┼─────────────┘
                   ▼
          ┌─────────────────┐
          │  Text Cleaning  │
          │  • Remove URLs  │
          │  • Normalize    │
          └─────────────────┘
                   │
          ┌────────┴────────┐
          ▼                 ▼
    ┌──────────┐      ┌──────────┐
    │  VADER   │      │TextBlob  │
    │Sentiment │      │Sentiment │
    └──────────┘      └──────────┘
          │                 │
          └────────┬────────┘
                   ▼
          ┌─────────────────┐
          │ Combined Score  │
          │  • Average      │
          │  • Weighted     │
          └─────────────────┘
                   │
                   ▼
          Overall Sentiment
          (-1 to +1)
```

**Sentiment Classification:**
```
Score > +0.05  → Positive/Bullish
Score -0.05 to +0.05 → Neutral
Score < -0.05  → Negative/Bearish
```

---

### 4. Market Agent Layer

**Purpose:** Portfolio management and strategy execution

**Components:**

```
┌─────────────────────────────────────┐
│         Market Agent                │
├─────────────────────────────────────┤
│                                     │
│  ┌──────────────────────────────┐  │
│  │  Portfolio Manager           │  │
│  │  • Track positions           │  │
│  │  • Calculate P&L             │  │
│  │  • Update prices             │  │
│  └──────────────────────────────┘  │
│                                     │
│  ┌──────────────────────────────┐  │
│  │  Risk Manager                │  │
│  │  • Calculate metrics         │  │
│  │  • Monitor exposure          │  │
│  │  • Generate alerts           │  │
│  └──────────────────────────────┘  │
│                                     │
│  ┌──────────────────────────────┐  │
│  │  Strategy Simulator          │  │
│  │  • Momentum                  │  │
│  │  • Mean Reversion            │  │
│  │  • Breakout                  │  │
│  └──────────────────────────────┘  │
│                                     │
└─────────────────────────────────────┘
```

**Strategy Execution Flow:**

```
Market Data
    ↓
Strategy Logic
    ↓
Generate Signal (Buy/Sell/Hold)
    ↓
Check Conditions
    ↓
Execute Trade (Simulated)
    ↓
Update Portfolio
    ↓
Calculate Metrics
    ↓
Record Transaction
```

---

### 5. Dashboard Layer

**Purpose:** Interactive web interface for monitoring

**Architecture:**

```
┌─────────────────────────────────────────────┐
│              Dash Application               │
├─────────────────────────────────────────────┤
│                                             │
│  ┌─────────────────────────────────────┐   │
│  │         Layout Components           │   │
│  │  • Asset Selector                   │   │
│  │  • Market Overview                  │   │
│  │  • Charts (Plotly)                  │   │
│  │  • Alerts Panel                     │   │
│  └─────────────────────────────────────┘   │
│                                             │
│  ┌─────────────────────────────────────┐   │
│  │         Callbacks                   │   │
│  │  • Data refresh                     │   │
│  │  • Chart updates                    │   │
│  │  • Alert generation                 │   │
│  └─────────────────────────────────────┘   │
│                                             │
│  ┌─────────────────────────────────────┐   │
│  │         State Management            │   │
│  │  • Market data cache                │   │
│  │  • Anomaly results                  │   │
│  │  • Predictions                      │   │
│  └─────────────────────────────────────┘   │
│                                             │
└─────────────────────────────────────────────┘
```

**Update Cycle:**

```
Timer Trigger (5 min)
    ↓
Fetch New Data
    ↓
Run Analysis
    ↓
Update State
    ↓
Trigger Callbacks
    ↓
Update UI Components
    ↓
Display to User
```

---

## Data Flow

### Complete Analysis Pipeline

```
1. User Request
    ↓
2. Data Collection
    • Fetch OHLCV data
    • Calculate indicators
    ↓
3. Anomaly Detection
    • Train models (if needed)
    • Detect anomalies
    • Calculate scores
    ↓
4. Price Prediction
    • Prepare sequences
    • Run LSTM model
    • Generate forecasts
    ↓
5. Sentiment Analysis
    • Fetch social data
    • Analyze sentiment
    • Aggregate scores
    ↓
6. Risk Analysis
    • Calculate metrics
    • Check thresholds
    • Generate alerts
    ↓
7. Generate Insights
    • Combine all data
    • Apply rules
    • Create recommendations
    ↓
8. Display Results
    • Update dashboard
    • Show alerts
    • Present insights
```

---

## Technology Stack

### Backend
```
Python 3.8+
├── Data Processing
│   ├── pandas
│   ├── numpy
│   └── ta (technical analysis)
├── Machine Learning
│   ├── tensorflow/keras
│   ├── scikit-learn
│   └── joblib
├── APIs
│   ├── yfinance
│   ├── ccxt
│   ├── requests
│   ├── tweepy
│   └── praw
└── Utilities
    ├── loguru
    ├── python-dotenv
    └── schedule
```

### Frontend
```
Dash/Plotly
├── dash
├── dash-bootstrap-components
├── plotly
└── flask (underlying)
```

---

## Design Patterns

### 1. Modular Design
- Each component is independent
- Clear interfaces between modules
- Easy to test and maintain

### 2. Configuration-Driven
- Centralized configuration
- Environment variables for secrets
- Easy customization without code changes

### 3. Error Handling
- Try-catch blocks throughout
- Graceful degradation
- Comprehensive logging

### 4. Caching Strategy
- In-memory state for dashboard
- Model persistence to disk
- Data caching for performance

---

## Scalability Considerations

### Current Architecture
- Single-threaded execution
- In-memory data storage
- Local model training

### Future Enhancements
- Multi-threading for parallel analysis
- Redis for distributed caching
- Database for persistent storage
- Cloud deployment (AWS/GCP/Azure)
- Microservices architecture
- Message queues for async processing

---

## Security Architecture

```
┌─────────────────────────────────────┐
│         Security Layers             │
├─────────────────────────────────────┤
│  1. Environment Variables (.env)    │
│     • API keys                      │
│     • Secrets                       │
├─────────────────────────────────────┤
│  2. Input Validation                │
│     • Data sanitization             │
│     • Type checking                 │
├─────────────────────────────────────┤
│  3. Rate Limiting                   │
│     • API call throttling           │
│     • Request queuing               │
├─────────────────────────────────────┤
│  4. Error Handling                  │
│     • No sensitive data in logs     │
│     • Graceful failures             │
└─────────────────────────────────────┘
```

---

## Performance Optimization

### Data Collection
- Batch requests when possible
- Cache frequently accessed data
- Parallel API calls (future)

### Model Training
- GPU acceleration support
- Reduced epochs for faster training
- Model persistence to avoid retraining

### Dashboard
- Efficient data structures
- Minimal re-rendering
- Lazy loading for charts

---

## Monitoring & Logging

```
┌─────────────────────────────────────┐
│         Logging System              │
├─────────────────────────────────────┤
│  Console Output                     │
│  • Real-time feedback               │
│  • Colored output                   │
├─────────────────────────────────────┤
│  File Logging                       │
│  • Daily rotation                   │
│  • 7-day retention                  │
│  • Structured format                │
├─────────────────────────────────────┤
│  Error Tracking                     │
│  • Exception details                │
│  • Stack traces                     │
│  • Context information              │
└─────────────────────────────────────┘
```

---

## Extension Points

### Adding New Data Sources
1. Create new method in `MarketDataCollector`
2. Implement data fetching logic
3. Standardize output format
4. Add to configuration

### Adding New ML Models
1. Create new class in `src/models/`
2. Implement train/predict methods
3. Integrate with main pipeline
4. Add to dashboard

### Adding New Strategies
1. Add strategy logic to `MarketAgent`
2. Implement buy/sell signals
3. Add to simulation options
4. Document strategy rules

---

## Testing Strategy

### Unit Tests (Future)
- Test individual components
- Mock external APIs
- Verify calculations

### Integration Tests (Future)
- Test component interactions
- End-to-end workflows
- Data pipeline validation

### Manual Testing
- Run example scripts
- Test dashboard functionality
- Verify API integrations

---

## Deployment Options

### Local Development
```
python main.py --mode dashboard
```

### Production (Future)
- Docker containerization
- Cloud deployment (AWS/GCP)
- Load balancing
- Auto-scaling
- Monitoring & alerting

---

This architecture provides a solid foundation for a production-ready market analysis system while remaining flexible for future enhancements.

