"""
Example Usage Scripts
Demonstrates various features of the AI Market Analyst
"""
from config import Config
from src.data_collection.market_data import MarketDataCollector
from src.models.anomaly_detector import AnomalyDetector
from src.models.predictor import PricePredictor
from src.sentiment.sentiment_analyzer import SentimentAnalyzer
from src.agent.market_agent import MarketAgent

def example_1_basic_analysis():
    """Example 1: Basic stock analysis"""
    print("\n" + "="*60)
    print("Example 1: Basic Stock Analysis")
    print("="*60 + "\n")
    
    # Collect data
    collector = MarketDataCollector()
    df = collector.get_stock_data('AAPL', period='3mo')
    
    print(f"Collected {len(df)} data points for AAPL")
    print(f"\nLatest data:")
    print(df.tail())
    
    # Display key metrics
    print(f"\nCurrent Price: ${df['Close'].iloc[-1]:.2f}")
    print(f"RSI: {df['RSI'].iloc[-1]:.2f}")
    print(f"MACD: {df['MACD'].iloc[-1]:.2f}")

def example_2_anomaly_detection():
    """Example 2: Anomaly detection"""
    print("\n" + "="*60)
    print("Example 2: Anomaly Detection")
    print("="*60 + "\n")
    
    # Collect data
    collector = MarketDataCollector()
    df = collector.get_stock_data('TSLA', period='3mo')
    
    # Train anomaly detector
    detector = AnomalyDetector(contamination=0.1)
    print("Training Isolation Forest...")
    detector.train_isolation_forest(df)
    
    print("Training LSTM Autoencoder...")
    detector.train_autoencoder(df, epochs=20)
    
    # Detect anomalies
    results = detector.detect_anomalies(df)
    
    if results.get('anomaly_score') is not None:
        anomaly_count = sum(1 for score in results['anomaly_score'] if score > 0.5)
        print(f"\nDetected {anomaly_count} anomalies out of {len(results['anomaly_score'])} data points")
        print(f"Latest anomaly score: {results['anomaly_score'][-1]:.2f}")

def example_3_price_prediction():
    """Example 3: Price prediction"""
    print("\n" + "="*60)
    print("Example 3: Price Prediction")
    print("="*60 + "\n")
    
    # Collect data
    collector = MarketDataCollector()
    df = collector.get_crypto_data('BTC', period='3mo')
    
    # Train predictor
    predictor = PricePredictor(lookback_window=60, prediction_horizon=7)
    print("Training LSTM predictor...")
    predictor.train(df, epochs=30)
    
    # Make predictions
    predictions, confidence = predictor.predict(df)
    
    current_price = df['Close'].iloc[-1]
    print(f"\nCurrent BTC Price: ${current_price:.2f}")
    print(f"Prediction Confidence: {confidence:.1%}")
    print(f"\n7-Day Forecast:")
    
    for i, pred in enumerate(predictions[:7], 1):
        change = ((pred - current_price) / current_price) * 100
        print(f"  Day {i}: ${pred:.2f} ({change:+.2f}%)")

def example_4_sentiment_analysis():
    """Example 4: Sentiment analysis"""
    print("\n" + "="*60)
    print("Example 4: Sentiment Analysis")
    print("="*60 + "\n")
    
    # Initialize sentiment analyzer (without API keys for demo)
    analyzer = SentimentAnalyzer()
    
    # Test sentiment on sample texts
    texts = [
        "Bitcoin is going to the moon! 🚀 Best investment ever!",
        "Market crash incoming. Sell everything now!",
        "Holding steady. Not sure what to do."
    ]
    
    print("Analyzing sample texts:\n")
    for text in texts:
        sentiment = analyzer.analyze_text_sentiment(text)
        print(f"Text: {text}")
        print(f"Sentiment: {sentiment['sentiment']} (Score: {sentiment['combined_score']:+.2f})")
        print()

def example_5_portfolio_management():
    """Example 5: Portfolio management"""
    print("\n" + "="*60)
    print("Example 5: Portfolio Management")
    print("="*60 + "\n")
    
    # Create agent
    agent = MarketAgent(risk_threshold=0.7)
    
    # Create portfolio
    portfolio = agent.create_portfolio("My Portfolio", initial_capital=10000)
    print(f"Created portfolio with ${portfolio.initial_capital:,.2f}")
    
    # Add positions
    agent.add_position("My Portfolio", "AAPL", "stock", quantity=10, price=150.00)
    agent.add_position("My Portfolio", "BTC", "crypto", quantity=0.5, price=40000.00)
    
    # Update prices
    agent.update_prices("My Portfolio", {
        "AAPL": 178.50,
        "BTC": 43000.00
    })
    
    # Get summary
    summary = agent.get_portfolio_summary("My Portfolio")
    
    print(f"\nPortfolio Summary:")
    print(f"Total Value: ${summary['total_value']:,.2f}")
    print(f"Cash: ${summary['cash']:,.2f}")
    print(f"Invested: ${summary['invested']:,.2f}")
    print(f"P&L: ${summary['profit_loss']:,.2f} ({summary['return_pct']:+.2f}%)")
    print(f"\nPositions:")
    
    for pos in summary['positions']:
        print(f"  {pos['symbol']}: {pos['quantity']} @ ${pos['current_price']:.2f} "
              f"(P&L: ${pos['profit_loss']:,.2f}, {pos['profit_loss_pct']:+.2f}%)")

def example_6_strategy_simulation():
    """Example 6: Strategy simulation"""
    print("\n" + "="*60)
    print("Example 6: Strategy Simulation")
    print("="*60 + "\n")
    
    # Collect data
    collector = MarketDataCollector()
    market_data = collector.get_batch_data(['AAPL', 'GOOGL', 'MSFT'], 'stock')
    
    # Create agent
    agent = MarketAgent()
    
    # Simulate strategies
    strategies = ['momentum', 'mean_reversion', 'breakout']
    
    for strategy in strategies:
        print(f"\nSimulating {strategy.upper()} strategy...")
        result = agent.simulate_strategy(strategy, market_data, initial_capital=10000)
        
        print(f"  Initial: ${result['initial_capital']:,.2f}")
        print(f"  Final: ${result.get('final_value', 0):,.2f}")
        print(f"  Return: {result.get('total_return', 0):.2f}%")
        print(f"  Sharpe: {result.get('sharpe_ratio', 0):.2f}")
        print(f"  Trades: {len(result.get('trades', []))}")

def main():
    """Run all examples"""
    print("\n" + "="*60)
    print("🤖 AI Market Analyst - Example Usage")
    print("="*60)
    
    examples = [
        ("Basic Analysis", example_1_basic_analysis),
        ("Anomaly Detection", example_2_anomaly_detection),
        ("Price Prediction", example_3_price_prediction),
        ("Sentiment Analysis", example_4_sentiment_analysis),
        ("Portfolio Management", example_5_portfolio_management),
        ("Strategy Simulation", example_6_strategy_simulation)
    ]
    
    print("\nAvailable examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    
    print("\nRunning all examples...\n")
    
    for name, func in examples:
        try:
            func()
        except Exception as e:
            print(f"\nError in {name}: {e}")
            print("Continuing with next example...\n")
    
    print("\n" + "="*60)
    print("Examples completed!")
    print("="*60 + "\n")

if __name__ == '__main__':
    main()

