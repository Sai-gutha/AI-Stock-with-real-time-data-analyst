"""
Main Application
AI-Driven Stock and Crypto Analyst with Real-time Anomaly Detection
"""
import sys
import argparse
from datetime import datetime
from loguru import logger
from config import Config
from src.data_collection.market_data import MarketDataCollector
from src.models.anomaly_detector import AnomalyDetector
from src.models.predictor import PricePredictor
from src.sentiment.sentiment_analyzer import SentimentAnalyzer
from src.agent.market_agent import MarketAgent
from src.dashboard.app import run_dashboard

# Configure logger
logger.remove()
logger.add(sys.stderr, format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>")
logger.add("logs/market_analyst_{time}.log", rotation="1 day", retention="7 days")

class MarketAnalystApp:
    """Main application class"""
    
    def __init__(self):
        logger.info("Initializing AI Market Analyst...")
        
        # Initialize components
        self.data_collector = MarketDataCollector(Config.COINMARKETCAP_API_KEY)
        self.anomaly_detector = AnomalyDetector(
            contamination=Config.ANOMALY_CONTAMINATION,
            lookback_window=Config.LOOKBACK_PERIOD
        )
        self.price_predictor = PricePredictor(
            lookback_window=Config.LOOKBACK_PERIOD,
            prediction_horizon=Config.PREDICTION_HORIZON
        )
        
        # Initialize sentiment analyzer
        twitter_config = {
            'api_key': Config.TWITTER_API_KEY,
            'api_secret': Config.TWITTER_API_SECRET,
            'access_token': Config.TWITTER_ACCESS_TOKEN,
            'access_secret': Config.TWITTER_ACCESS_SECRET
        } if Config.TWITTER_API_KEY else None
        
        reddit_config = {
            'client_id': Config.REDDIT_CLIENT_ID,
            'client_secret': Config.REDDIT_CLIENT_SECRET,
            'user_agent': Config.REDDIT_USER_AGENT
        } if Config.REDDIT_CLIENT_ID else None
        
        self.sentiment_analyzer = SentimentAnalyzer(twitter_config, reddit_config)
        
        # Initialize market agent
        self.market_agent = MarketAgent(risk_threshold=Config.RISK_THRESHOLD)
        
        logger.info("✓ All components initialized successfully")
    
    def analyze_symbol(self, symbol: str, asset_type: str = 'stock'):
        """
        Perform comprehensive analysis on a symbol
        
        Args:
            symbol: Asset symbol
            asset_type: 'stock' or 'crypto'
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"Analyzing {symbol} ({asset_type.upper()})")
        logger.info(f"{'='*60}\n")
        
        # 1. Collect market data
        logger.info("📊 Collecting market data...")
        if asset_type == 'stock':
            df = self.data_collector.get_stock_data(symbol, period='3mo')
        else:
            df = self.data_collector.get_crypto_data(symbol, period='3mo')
        
        if df.empty:
            logger.error(f"No data available for {symbol}")
            return
        
        logger.info(f"✓ Collected {len(df)} data points")
        
        # Display current price
        current_price = df['Close'].iloc[-1]
        prev_price = df['Close'].iloc[-2]
        price_change = ((current_price - prev_price) / prev_price) * 100
        
        logger.info(f"\n💰 Current Price: ${current_price:.2f}")
        logger.info(f"📈 24h Change: {price_change:+.2f}%")
        logger.info(f"📊 Volume: {df['Volume'].iloc[-1]:,.0f}")
        
        # 2. Detect anomalies
        logger.info("\n🔍 Detecting anomalies...")
        self.anomaly_detector.train_isolation_forest(df)
        
        if len(df) >= Config.LOOKBACK_PERIOD:
            self.anomaly_detector.train_autoencoder(df, epochs=30)
        
        anomaly_results = self.anomaly_detector.detect_anomalies(df)
        
        if anomaly_results.get('anomaly_score') is not None:
            recent_anomaly_score = anomaly_results['anomaly_score'][-1]
            logger.info(f"✓ Anomaly Score: {recent_anomaly_score:.2f}")
            
            if recent_anomaly_score > 0.5:
                logger.warning("⚠️  High anomaly detected! Unusual market behavior.")
            else:
                logger.info("✓ No significant anomalies detected")
        
        # 3. Make predictions
        if len(df) >= Config.LOOKBACK_PERIOD:
            logger.info("\n🔮 Generating price predictions...")
            self.price_predictor.train(df, epochs=30)
            predictions, confidence = self.price_predictor.predict(df)
            
            if len(predictions) > 0:
                logger.info(f"✓ Prediction Confidence: {confidence:.1%}")
                logger.info(f"📊 7-day forecast:")
                for i, pred in enumerate(predictions[:7], 1):
                    change = ((pred - current_price) / current_price) * 100
                    logger.info(f"   Day {i}: ${pred:.2f} ({change:+.2f}%)")
        
        # 4. Analyze sentiment
        logger.info("\n💭 Analyzing market sentiment...")
        sentiment_data = self.sentiment_analyzer.get_comprehensive_sentiment(symbol, asset_type)
        
        overall_sentiment = sentiment_data.get('overall_sentiment', 0)
        classification = sentiment_data.get('overall_classification', 'neutral')
        
        logger.info(f"✓ Overall Sentiment: {overall_sentiment:+.2f} ({classification.upper()})")
        
        for source, data in sentiment_data.get('sources', {}).items():
            if data.get('sample_size', 0) > 0:
                logger.info(f"   {source.capitalize()}: {data.get('avg_sentiment', 0):+.2f} ({data['sample_size']} samples)")
        
        # 5. Generate insights
        logger.info("\n💡 AI Insights:")
        self._generate_insights(symbol, df, anomaly_results, sentiment_data, predictions if len(df) >= Config.LOOKBACK_PERIOD else None)
        
        logger.info(f"\n{'='*60}\n")
    
    def _generate_insights(self, symbol, df, anomaly_results, sentiment_data, predictions):
        """Generate AI-driven insights"""
        insights = []
        
        # Volume analysis
        if 'Volume_Ratio' in df.columns:
            recent_volume_ratio = df['Volume_Ratio'].tail(5).mean()
            if recent_volume_ratio > 1.5:
                insights.append(f"📊 Volume on {symbol} up {(recent_volume_ratio-1)*100:.0f}% above average")
        
        # RSI analysis
        if 'RSI' in df.columns:
            rsi = df['RSI'].iloc[-1]
            if rsi > 70:
                insights.append(f"⚠️  {symbol} is overbought (RSI: {rsi:.1f}). Consider taking profits.")
            elif rsi < 30:
                insights.append(f"💚 {symbol} is oversold (RSI: {rsi:.1f}). Potential buying opportunity.")
        
        # Sentiment analysis
        overall_sentiment = sentiment_data.get('overall_sentiment', 0)
        if overall_sentiment > 0.3:
            insights.append(f"😊 Strong positive sentiment. Market mood is bullish.")
        elif overall_sentiment < -0.3:
            insights.append(f"😟 Negative sentiment detected. Suggest caution.")
        
        # Anomaly warning
        if anomaly_results.get('anomaly_score') is not None:
            recent_score = anomaly_results['anomaly_score'][-1]
            if recent_score > 0.5:
                insights.append(f"🚨 Anomaly detected! Prior patterns suggest potential volatility.")
        
        # Prediction insight
        if predictions is not None and len(predictions) > 0:
            current_price = df['Close'].iloc[-1]
            pred_change = ((predictions[6] - current_price) / current_price) * 100
            if abs(pred_change) > 5:
                direction = "increase" if pred_change > 0 else "decrease"
                insights.append(f"🔮 Model predicts {abs(pred_change):.1f}% {direction} over next 7 days.")
        
        # Display insights
        if insights:
            for insight in insights:
                logger.info(f"   • {insight}")
        else:
            logger.info("   • Market conditions appear normal. Continue monitoring.")
    
    def run_portfolio_simulation(self):
        """Run portfolio simulation with different strategies"""
        logger.info("\n" + "="*60)
        logger.info("Running Portfolio Strategy Simulations")
        logger.info("="*60 + "\n")
        
        # Collect data for multiple symbols
        logger.info("📊 Collecting market data for simulation...")
        market_data = self.data_collector.get_batch_data(Config.STOCK_SYMBOLS[:3], 'stock')
        
        if not market_data:
            logger.error("Failed to collect market data")
            return
        
        strategies = ['momentum', 'mean_reversion', 'breakout']
        results = {}
        
        for strategy in strategies:
            logger.info(f"\n🎯 Simulating {strategy.upper()} strategy...")
            result = self.market_agent.simulate_strategy(strategy, market_data, initial_capital=10000)
            results[strategy] = result
            
            logger.info(f"   Initial Capital: ${result['initial_capital']:,.2f}")
            logger.info(f"   Final Value: ${result.get('final_value', 0):,.2f}")
            logger.info(f"   Total Return: {result.get('total_return', 0):.2f}%")
            logger.info(f"   Sharpe Ratio: {result.get('sharpe_ratio', 0):.2f}")
            logger.info(f"   Max Drawdown: {result.get('max_drawdown', 0):.2f}%")
            logger.info(f"   Win Rate: {result.get('win_rate', 0):.1%}")
            logger.info(f"   Total Trades: {len(result.get('trades', []))}")
        
        # Find best strategy
        best_strategy = max(results.items(), key=lambda x: x[1].get('total_return', 0))
        logger.info(f"\n🏆 Best Strategy: {best_strategy[0].upper()} with {best_strategy[1]['total_return']:.2f}% return")
        
        logger.info("\n" + "="*60 + "\n")
    
    def run_dashboard(self):
        """Launch the interactive dashboard"""
        logger.info("🚀 Launching interactive dashboard...")
        logger.info(f"Dashboard will be available at http://localhost:{Config.DASH_PORT}")
        run_dashboard(Config.DASH_HOST, Config.DASH_PORT, Config.DASH_DEBUG)

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='AI-Driven Stock and Crypto Analyst')
    parser.add_argument('--mode', choices=['analyze', 'simulate', 'dashboard'], default='dashboard',
                       help='Operation mode')
    parser.add_argument('--symbol', type=str, help='Symbol to analyze')
    parser.add_argument('--type', choices=['stock', 'crypto'], default='stock',
                       help='Asset type')
    
    args = parser.parse_args()
    
    # Print banner
    print("\n" + "="*60)
    print("🤖 AI-DRIVEN STOCK & CRYPTO ANALYST")
    print("Real-time Market Monitoring with Anomaly Detection")
    print("="*60 + "\n")
    
    app = MarketAnalystApp()
    
    if args.mode == 'analyze':
        if not args.symbol:
            logger.error("Please provide a symbol with --symbol")
            return
        app.analyze_symbol(args.symbol, args.type)
    
    elif args.mode == 'simulate':
        app.run_portfolio_simulation()
    
    elif args.mode == 'dashboard':
        app.run_dashboard()

if __name__ == '__main__':
    main()

