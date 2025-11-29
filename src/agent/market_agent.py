"""
Market Agent Module
Intelligent agent for portfolio tracking, strategy simulation, and risk alerts
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from loguru import logger
from dataclasses import dataclass, field

@dataclass
class Position:
    """Represents a trading position"""
    symbol: str
    asset_type: str  # 'stock' or 'crypto'
    quantity: float
    entry_price: float
    entry_date: datetime
    current_price: float = 0.0
    
    @property
    def value(self) -> float:
        """Current position value"""
        return self.quantity * self.current_price
    
    @property
    def cost_basis(self) -> float:
        """Original investment"""
        return self.quantity * self.entry_price
    
    @property
    def profit_loss(self) -> float:
        """Profit or loss"""
        return self.value - self.cost_basis
    
    @property
    def profit_loss_pct(self) -> float:
        """Profit or loss percentage"""
        if self.cost_basis == 0:
            return 0.0
        return (self.profit_loss / self.cost_basis) * 100

@dataclass
class Portfolio:
    """Represents a trading portfolio"""
    name: str
    initial_capital: float
    cash: float
    positions: List[Position] = field(default_factory=list)
    transaction_history: List[Dict] = field(default_factory=list)
    
    @property
    def total_value(self) -> float:
        """Total portfolio value"""
        return self.cash + sum(pos.value for pos in self.positions)
    
    @property
    def total_invested(self) -> float:
        """Total amount invested"""
        return sum(pos.cost_basis for pos in self.positions)
    
    @property
    def total_profit_loss(self) -> float:
        """Total profit or loss"""
        return sum(pos.profit_loss for pos in self.positions)
    
    @property
    def total_return_pct(self) -> float:
        """Total return percentage"""
        if self.initial_capital == 0:
            return 0.0
        return ((self.total_value - self.initial_capital) / self.initial_capital) * 100

class MarketAgent:
    """Intelligent agent for market analysis and portfolio management"""
    
    def __init__(self, risk_threshold: float = 0.7):
        """
        Initialize market agent
        
        Args:
            risk_threshold: Risk threshold for alerts (0-1)
        """
        self.risk_threshold = risk_threshold
        self.portfolios: Dict[str, Portfolio] = {}
        self.alerts: List[Dict] = []
        
    def create_portfolio(self, name: str, initial_capital: float) -> Portfolio:
        """
        Create a new portfolio
        
        Args:
            name: Portfolio name
            initial_capital: Initial capital
        
        Returns:
            Portfolio object
        """
        portfolio = Portfolio(
            name=name,
            initial_capital=initial_capital,
            cash=initial_capital
        )
        self.portfolios[name] = portfolio
        logger.info(f"Created portfolio '{name}' with ${initial_capital:,.2f}")
        return portfolio
    
    def add_position(self, portfolio_name: str, symbol: str, asset_type: str,
                    quantity: float, price: float) -> bool:
        """
        Add a position to portfolio
        
        Args:
            portfolio_name: Portfolio name
            symbol: Asset symbol
            asset_type: 'stock' or 'crypto'
            quantity: Quantity to buy
            price: Purchase price
        
        Returns:
            True if successful
        """
        if portfolio_name not in self.portfolios:
            logger.error(f"Portfolio '{portfolio_name}' not found")
            return False
        
        portfolio = self.portfolios[portfolio_name]
        cost = quantity * price
        
        if cost > portfolio.cash:
            logger.warning(f"Insufficient funds. Need ${cost:,.2f}, have ${portfolio.cash:,.2f}")
            return False
        
        # Create position
        position = Position(
            symbol=symbol,
            asset_type=asset_type,
            quantity=quantity,
            entry_price=price,
            entry_date=datetime.now(),
            current_price=price
        )
        
        portfolio.positions.append(position)
        portfolio.cash -= cost
        
        # Record transaction
        portfolio.transaction_history.append({
            'type': 'buy',
            'symbol': symbol,
            'quantity': quantity,
            'price': price,
            'cost': cost,
            'timestamp': datetime.now()
        })
        
        logger.info(f"Added position: {quantity} {symbol} @ ${price:.2f}")
        return True
    
    def remove_position(self, portfolio_name: str, symbol: str, quantity: Optional[float] = None) -> bool:
        """
        Remove a position from portfolio
        
        Args:
            portfolio_name: Portfolio name
            symbol: Asset symbol
            quantity: Quantity to sell (None = sell all)
        
        Returns:
            True if successful
        """
        if portfolio_name not in self.portfolios:
            logger.error(f"Portfolio '{portfolio_name}' not found")
            return False
        
        portfolio = self.portfolios[portfolio_name]
        
        # Find position
        position = None
        for pos in portfolio.positions:
            if pos.symbol == symbol:
                position = pos
                break
        
        if not position:
            logger.error(f"Position {symbol} not found")
            return False
        
        # Determine quantity to sell
        sell_quantity = quantity if quantity else position.quantity
        
        if sell_quantity > position.quantity:
            logger.warning(f"Cannot sell {sell_quantity}, only have {position.quantity}")
            return False
        
        # Calculate proceeds
        proceeds = sell_quantity * position.current_price
        portfolio.cash += proceeds
        
        # Record transaction
        portfolio.transaction_history.append({
            'type': 'sell',
            'symbol': symbol,
            'quantity': sell_quantity,
            'price': position.current_price,
            'proceeds': proceeds,
            'timestamp': datetime.now()
        })
        
        # Update or remove position
        if sell_quantity == position.quantity:
            portfolio.positions.remove(position)
        else:
            position.quantity -= sell_quantity
        
        logger.info(f"Sold {sell_quantity} {symbol} @ ${position.current_price:.2f}")
        return True
    
    def update_prices(self, portfolio_name: str, prices: Dict[str, float]) -> None:
        """
        Update current prices for portfolio positions
        
        Args:
            portfolio_name: Portfolio name
            prices: Dictionary mapping symbols to current prices
        """
        if portfolio_name not in self.portfolios:
            return
        
        portfolio = self.portfolios[portfolio_name]
        
        for position in portfolio.positions:
            if position.symbol in prices:
                position.current_price = prices[position.symbol]
    
    def calculate_risk_metrics(self, portfolio_name: str, market_data: Dict[str, pd.DataFrame]) -> Dict:
        """
        Calculate risk metrics for portfolio
        
        Args:
            portfolio_name: Portfolio name
            market_data: Dictionary mapping symbols to market data DataFrames
        
        Returns:
            Dictionary with risk metrics
        """
        if portfolio_name not in self.portfolios:
            return {}
        
        portfolio = self.portfolios[portfolio_name]
        
        if not portfolio.positions:
            return {'risk_score': 0.0, 'message': 'No positions'}
        
        risk_metrics = {
            'portfolio_volatility': 0.0,
            'max_drawdown': 0.0,
            'sharpe_ratio': 0.0,
            'var_95': 0.0,  # Value at Risk (95%)
            'position_risks': {}
        }
        
        # Calculate metrics for each position
        volatilities = []
        weights = []
        
        for position in portfolio.positions:
            if position.symbol not in market_data:
                continue
            
            df = market_data[position.symbol]
            
            if 'Volatility' in df.columns:
                volatility = df['Volatility'].iloc[-1]
                volatilities.append(volatility)
                
                weight = position.value / portfolio.total_value
                weights.append(weight)
                
                risk_metrics['position_risks'][position.symbol] = {
                    'volatility': volatility,
                    'weight': weight,
                    'contribution': volatility * weight
                }
        
        # Portfolio-level metrics
        if volatilities and weights:
            # Weighted average volatility
            risk_metrics['portfolio_volatility'] = np.average(volatilities, weights=weights)
            
            # Simple VaR calculation
            risk_metrics['var_95'] = portfolio.total_value * risk_metrics['portfolio_volatility'] * 1.645
        
        # Calculate overall risk score (0-1)
        risk_score = min(risk_metrics['portfolio_volatility'] * 10, 1.0)
        risk_metrics['risk_score'] = risk_score
        
        # Risk classification
        if risk_score < 0.3:
            risk_metrics['risk_level'] = 'low'
        elif risk_score < 0.7:
            risk_metrics['risk_level'] = 'medium'
        else:
            risk_metrics['risk_level'] = 'high'
        
        return risk_metrics
    
    def generate_alerts(self, portfolio_name: str, market_data: Dict[str, pd.DataFrame],
                       anomaly_results: Dict[str, Dict], sentiment_data: Dict[str, Dict]) -> List[Dict]:
        """
        Generate risk alerts based on market conditions
        
        Args:
            portfolio_name: Portfolio name
            market_data: Market data for assets
            anomaly_results: Anomaly detection results
            sentiment_data: Sentiment analysis results
        
        Returns:
            List of alert dictionaries
        """
        alerts = []
        
        if portfolio_name not in self.portfolios:
            return alerts
        
        portfolio = self.portfolios[portfolio_name]
        
        for position in portfolio.positions:
            symbol = position.symbol
            
            # Check for anomalies
            if symbol in anomaly_results:
                anomaly_data = anomaly_results[symbol]
                if anomaly_data.get('anomaly_score') is not None:
                    recent_scores = anomaly_data['anomaly_score'][-5:]
                    if np.mean(recent_scores) > 0.5:
                        alerts.append({
                            'type': 'anomaly',
                            'severity': 'high',
                            'symbol': symbol,
                            'message': f"Anomaly detected in {symbol}. Unusual market behavior.",
                            'timestamp': datetime.now()
                        })
            
            # Check for negative sentiment
            if symbol in sentiment_data:
                sentiment = sentiment_data[symbol]
                if sentiment.get('overall_sentiment', 0) < -0.3:
                    alerts.append({
                        'type': 'sentiment',
                        'severity': 'medium',
                        'symbol': symbol,
                        'message': f"Negative sentiment detected for {symbol}. Market mood is bearish.",
                        'timestamp': datetime.now()
                    })
            
            # Check for large losses
            if position.profit_loss_pct < -10:
                alerts.append({
                    'type': 'loss',
                    'severity': 'high',
                    'symbol': symbol,
                    'message': f"{symbol} down {abs(position.profit_loss_pct):.1f}%. Consider reviewing position.",
                    'timestamp': datetime.now()
                })
            
            # Check for high volatility
            if symbol in market_data:
                df = market_data[symbol]
                if 'Volatility' in df.columns:
                    recent_vol = df['Volatility'].tail(5).mean()
                    historical_vol = df['Volatility'].mean()
                    
                    if recent_vol > historical_vol * 2:
                        alerts.append({
                            'type': 'volatility',
                            'severity': 'medium',
                            'symbol': symbol,
                            'message': f"High volatility in {symbol}. Recent volatility 2x above average.",
                            'timestamp': datetime.now()
                        })
        
        # Store alerts
        self.alerts.extend(alerts)
        
        if alerts:
            logger.warning(f"Generated {len(alerts)} alerts for portfolio '{portfolio_name}'")
        
        return alerts
    
    def simulate_strategy(self, strategy_name: str, market_data: Dict[str, pd.DataFrame],
                         initial_capital: float = 10000) -> Dict:
        """
        Simulate a trading strategy
        
        Args:
            strategy_name: Name of strategy ('momentum', 'mean_reversion', 'breakout')
            market_data: Historical market data
            initial_capital: Initial capital for simulation
        
        Returns:
            Dictionary with simulation results
        """
        logger.info(f"Simulating {strategy_name} strategy with ${initial_capital:,.2f}")
        
        # Create simulation portfolio
        sim_portfolio = Portfolio(
            name=f"sim_{strategy_name}",
            initial_capital=initial_capital,
            cash=initial_capital
        )
        
        results = {
            'strategy': strategy_name,
            'initial_capital': initial_capital,
            'trades': [],
            'daily_values': []
        }
        
        # Simple momentum strategy simulation
        if strategy_name == 'momentum':
            results = self._simulate_momentum_strategy(sim_portfolio, market_data)
        elif strategy_name == 'mean_reversion':
            results = self._simulate_mean_reversion_strategy(sim_portfolio, market_data)
        elif strategy_name == 'breakout':
            results = self._simulate_breakout_strategy(sim_portfolio, market_data)
        
        # Calculate performance metrics
        if results['daily_values']:
            values = np.array(results['daily_values'])
            returns = np.diff(values) / values[:-1]
            
            results['final_value'] = sim_portfolio.total_value
            results['total_return'] = sim_portfolio.total_return_pct
            results['sharpe_ratio'] = np.mean(returns) / np.std(returns) * np.sqrt(252) if len(returns) > 0 else 0
            results['max_drawdown'] = self._calculate_max_drawdown(values)
            results['win_rate'] = len([t for t in results['trades'] if t.get('profit', 0) > 0]) / len(results['trades']) if results['trades'] else 0
        
        logger.info(f"Strategy simulation complete. Final value: ${sim_portfolio.total_value:,.2f}")
        return results
    
    def _simulate_momentum_strategy(self, portfolio: Portfolio, market_data: Dict[str, pd.DataFrame]) -> Dict:
        """Simulate momentum strategy"""
        results = {'trades': [], 'daily_values': [portfolio.total_value]}
        
        # Simple momentum: buy when price > SMA_20
        for symbol, df in market_data.items():
            if 'SMA_20' not in df.columns or len(df) < 30:
                continue
            
            for i in range(20, len(df)):
                current_price = df['Close'].iloc[i]
                sma = df['SMA_20'].iloc[i]
                
                # Buy signal
                if current_price > sma and portfolio.cash > current_price:
                    quantity = 1
                    cost = quantity * current_price
                    if cost <= portfolio.cash:
                        position = Position(
                            symbol=symbol,
                            asset_type='stock',
                            quantity=quantity,
                            entry_price=current_price,
                            entry_date=df.index[i],
                            current_price=current_price
                        )
                        portfolio.positions.append(position)
                        portfolio.cash -= cost
                        results['trades'].append({'type': 'buy', 'symbol': symbol, 'price': current_price})
                
                # Sell signal
                elif current_price < sma:
                    for pos in portfolio.positions[:]:
                        if pos.symbol == symbol:
                            proceeds = pos.quantity * current_price
                            portfolio.cash += proceeds
                            profit = proceeds - pos.cost_basis
                            portfolio.positions.remove(pos)
                            results['trades'].append({'type': 'sell', 'symbol': symbol, 'price': current_price, 'profit': profit})
                
                # Update position prices
                for pos in portfolio.positions:
                    if pos.symbol == symbol:
                        pos.current_price = current_price
                
                results['daily_values'].append(portfolio.total_value)
        
        return results
    
    def _simulate_mean_reversion_strategy(self, portfolio: Portfolio, market_data: Dict[str, pd.DataFrame]) -> Dict:
        """Simulate mean reversion strategy"""
        results = {'trades': [], 'daily_values': [portfolio.total_value]}
        
        # Buy when price < lower Bollinger Band, sell when > upper
        for symbol, df in market_data.items():
            if 'BB_Lower' not in df.columns or 'BB_Upper' not in df.columns:
                continue
            
            for i in range(20, len(df)):
                current_price = df['Close'].iloc[i]
                bb_lower = df['BB_Lower'].iloc[i]
                bb_upper = df['BB_Upper'].iloc[i]
                
                # Buy signal (oversold)
                if current_price < bb_lower and portfolio.cash > current_price:
                    quantity = 1
                    cost = quantity * current_price
                    if cost <= portfolio.cash:
                        position = Position(
                            symbol=symbol,
                            asset_type='stock',
                            quantity=quantity,
                            entry_price=current_price,
                            entry_date=df.index[i],
                            current_price=current_price
                        )
                        portfolio.positions.append(position)
                        portfolio.cash -= cost
                        results['trades'].append({'type': 'buy', 'symbol': symbol, 'price': current_price})
                
                # Sell signal (overbought)
                elif current_price > bb_upper:
                    for pos in portfolio.positions[:]:
                        if pos.symbol == symbol:
                            proceeds = pos.quantity * current_price
                            portfolio.cash += proceeds
                            profit = proceeds - pos.cost_basis
                            portfolio.positions.remove(pos)
                            results['trades'].append({'type': 'sell', 'symbol': symbol, 'price': current_price, 'profit': profit})
                
                # Update prices
                for pos in portfolio.positions:
                    if pos.symbol == symbol:
                        pos.current_price = current_price
                
                results['daily_values'].append(portfolio.total_value)
        
        return results
    
    def _simulate_breakout_strategy(self, portfolio: Portfolio, market_data: Dict[str, pd.DataFrame]) -> Dict:
        """Simulate breakout strategy"""
        results = {'trades': [], 'daily_values': [portfolio.total_value]}
        
        # Buy on volume breakout with price increase
        for symbol, df in market_data.items():
            if 'Volume_Ratio' not in df.columns:
                continue
            
            for i in range(20, len(df)):
                current_price = df['Close'].iloc[i]
                volume_ratio = df['Volume_Ratio'].iloc[i]
                price_change = df['Price_Change'].iloc[i]
                
                # Buy signal (high volume + price increase)
                if volume_ratio > 2 and price_change > 0.02 and portfolio.cash > current_price:
                    quantity = 1
                    cost = quantity * current_price
                    if cost <= portfolio.cash:
                        position = Position(
                            symbol=symbol,
                            asset_type='stock',
                            quantity=quantity,
                            entry_price=current_price,
                            entry_date=df.index[i],
                            current_price=current_price
                        )
                        portfolio.positions.append(position)
                        portfolio.cash -= cost
                        results['trades'].append({'type': 'buy', 'symbol': symbol, 'price': current_price})
                
                # Update prices and check for stop loss
                for pos in portfolio.positions[:]:
                    if pos.symbol == symbol:
                        pos.current_price = current_price
                        # Stop loss at -5%
                        if pos.profit_loss_pct < -5:
                            proceeds = pos.quantity * current_price
                            portfolio.cash += proceeds
                            profit = proceeds - pos.cost_basis
                            portfolio.positions.remove(pos)
                            results['trades'].append({'type': 'sell', 'symbol': symbol, 'price': current_price, 'profit': profit})
                
                results['daily_values'].append(portfolio.total_value)
        
        return results
    
    def _calculate_max_drawdown(self, values: np.ndarray) -> float:
        """Calculate maximum drawdown"""
        peak = values[0]
        max_dd = 0
        
        for value in values:
            if value > peak:
                peak = value
            dd = (peak - value) / peak
            if dd > max_dd:
                max_dd = dd
        
        return max_dd * 100
    
    def get_portfolio_summary(self, portfolio_name: str) -> Dict:
        """Get comprehensive portfolio summary"""
        if portfolio_name not in self.portfolios:
            return {}
        
        portfolio = self.portfolios[portfolio_name]
        
        summary = {
            'name': portfolio.name,
            'total_value': portfolio.total_value,
            'cash': portfolio.cash,
            'invested': portfolio.total_invested,
            'profit_loss': portfolio.total_profit_loss,
            'return_pct': portfolio.total_return_pct,
            'num_positions': len(portfolio.positions),
            'positions': []
        }
        
        for pos in portfolio.positions:
            summary['positions'].append({
                'symbol': pos.symbol,
                'asset_type': pos.asset_type,
                'quantity': pos.quantity,
                'entry_price': pos.entry_price,
                'current_price': pos.current_price,
                'value': pos.value,
                'profit_loss': pos.profit_loss,
                'profit_loss_pct': pos.profit_loss_pct
            })
        
        return summary

