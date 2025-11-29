"""
Utility Functions
Helper functions for the AI Market Analyst
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import json

def calculate_returns(prices: pd.Series) -> pd.Series:
    """Calculate returns from price series"""
    return prices.pct_change()

def calculate_cumulative_returns(prices: pd.Series) -> pd.Series:
    """Calculate cumulative returns"""
    returns = calculate_returns(prices)
    return (1 + returns).cumprod() - 1

def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.02) -> float:
    """
    Calculate Sharpe ratio
    
    Args:
        returns: Series of returns
        risk_free_rate: Annual risk-free rate
    
    Returns:
        Sharpe ratio
    """
    excess_returns = returns - risk_free_rate / 252  # Daily risk-free rate
    if len(excess_returns) == 0 or excess_returns.std() == 0:
        return 0.0
    return np.sqrt(252) * excess_returns.mean() / excess_returns.std()

def calculate_max_drawdown(prices: pd.Series) -> float:
    """
    Calculate maximum drawdown
    
    Args:
        prices: Series of prices
    
    Returns:
        Maximum drawdown as percentage
    """
    cumulative = (1 + prices.pct_change()).cumprod()
    running_max = cumulative.expanding().max()
    drawdown = (cumulative - running_max) / running_max
    return drawdown.min() * 100

def calculate_volatility(returns: pd.Series, annualize: bool = True) -> float:
    """
    Calculate volatility
    
    Args:
        returns: Series of returns
        annualize: Whether to annualize the volatility
    
    Returns:
        Volatility
    """
    vol = returns.std()
    if annualize:
        vol *= np.sqrt(252)
    return vol

def calculate_var(returns: pd.Series, confidence: float = 0.95) -> float:
    """
    Calculate Value at Risk (VaR)
    
    Args:
        returns: Series of returns
        confidence: Confidence level
    
    Returns:
        VaR at specified confidence level
    """
    return np.percentile(returns, (1 - confidence) * 100)

def calculate_cvar(returns: pd.Series, confidence: float = 0.95) -> float:
    """
    Calculate Conditional Value at Risk (CVaR)
    
    Args:
        returns: Series of returns
        confidence: Confidence level
    
    Returns:
        CVaR at specified confidence level
    """
    var = calculate_var(returns, confidence)
    return returns[returns <= var].mean()

def calculate_beta(asset_returns: pd.Series, market_returns: pd.Series) -> float:
    """
    Calculate beta relative to market
    
    Args:
        asset_returns: Asset returns
        market_returns: Market returns
    
    Returns:
        Beta coefficient
    """
    covariance = np.cov(asset_returns, market_returns)[0][1]
    market_variance = np.var(market_returns)
    
    if market_variance == 0:
        return 0.0
    
    return covariance / market_variance

def calculate_alpha(asset_returns: pd.Series, market_returns: pd.Series, 
                   risk_free_rate: float = 0.02) -> float:
    """
    Calculate alpha (excess return)
    
    Args:
        asset_returns: Asset returns
        market_returns: Market returns
        risk_free_rate: Annual risk-free rate
    
    Returns:
        Alpha
    """
    beta = calculate_beta(asset_returns, market_returns)
    
    asset_return = asset_returns.mean() * 252
    market_return = market_returns.mean() * 252
    
    expected_return = risk_free_rate + beta * (market_return - risk_free_rate)
    
    return asset_return - expected_return

def calculate_information_ratio(asset_returns: pd.Series, 
                                benchmark_returns: pd.Series) -> float:
    """
    Calculate information ratio
    
    Args:
        asset_returns: Asset returns
        benchmark_returns: Benchmark returns
    
    Returns:
        Information ratio
    """
    excess_returns = asset_returns - benchmark_returns
    
    if excess_returns.std() == 0:
        return 0.0
    
    return np.sqrt(252) * excess_returns.mean() / excess_returns.std()

def calculate_sortino_ratio(returns: pd.Series, risk_free_rate: float = 0.02) -> float:
    """
    Calculate Sortino ratio (focuses on downside risk)
    
    Args:
        returns: Series of returns
        risk_free_rate: Annual risk-free rate
    
    Returns:
        Sortino ratio
    """
    excess_returns = returns - risk_free_rate / 252
    downside_returns = excess_returns[excess_returns < 0]
    
    if len(downside_returns) == 0 or downside_returns.std() == 0:
        return 0.0
    
    return np.sqrt(252) * excess_returns.mean() / downside_returns.std()

def calculate_calmar_ratio(returns: pd.Series) -> float:
    """
    Calculate Calmar ratio (return / max drawdown)
    
    Args:
        returns: Series of returns
    
    Returns:
        Calmar ratio
    """
    annual_return = returns.mean() * 252
    max_dd = abs(calculate_max_drawdown(returns))
    
    if max_dd == 0:
        return 0.0
    
    return annual_return / max_dd

def format_currency(value: float) -> str:
    """Format value as currency"""
    return f"${value:,.2f}"

def format_percentage(value: float) -> str:
    """Format value as percentage"""
    return f"{value:.2f}%"

def format_large_number(value: float) -> str:
    """Format large numbers with K, M, B suffixes"""
    if abs(value) >= 1e9:
        return f"{value/1e9:.2f}B"
    elif abs(value) >= 1e6:
        return f"{value/1e6:.2f}M"
    elif abs(value) >= 1e3:
        return f"{value/1e3:.2f}K"
    else:
        return f"{value:.2f}"

def save_results_to_json(results: Dict, filename: str) -> None:
    """Save results to JSON file"""
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2, default=str)

def load_results_from_json(filename: str) -> Dict:
    """Load results from JSON file"""
    with open(filename, 'r') as f:
        return json.load(f)

def generate_report(symbol: str, data: Dict) -> str:
    """
    Generate a text report
    
    Args:
        symbol: Asset symbol
        data: Analysis data
    
    Returns:
        Formatted report string
    """
    report = []
    report.append("="*60)
    report.append(f"MARKET ANALYSIS REPORT: {symbol}")
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append("="*60)
    report.append("")
    
    if 'price' in data:
        report.append("PRICE INFORMATION")
        report.append("-"*60)
        report.append(f"Current Price: {format_currency(data['price'])}")
        if 'price_change' in data:
            report.append(f"24h Change: {format_percentage(data['price_change'])}")
        report.append("")
    
    if 'technical_indicators' in data:
        report.append("TECHNICAL INDICATORS")
        report.append("-"*60)
        for key, value in data['technical_indicators'].items():
            report.append(f"{key}: {value:.2f}")
        report.append("")
    
    if 'anomaly_score' in data:
        report.append("ANOMALY DETECTION")
        report.append("-"*60)
        report.append(f"Anomaly Score: {data['anomaly_score']:.2f}")
        status = "⚠️ ALERT" if data['anomaly_score'] > 0.5 else "✓ Normal"
        report.append(f"Status: {status}")
        report.append("")
    
    if 'sentiment' in data:
        report.append("SENTIMENT ANALYSIS")
        report.append("-"*60)
        report.append(f"Overall Sentiment: {data['sentiment']:.2f}")
        classification = "Bullish" if data['sentiment'] > 0.1 else "Bearish" if data['sentiment'] < -0.1 else "Neutral"
        report.append(f"Classification: {classification}")
        report.append("")
    
    if 'predictions' in data:
        report.append("PRICE PREDICTIONS")
        report.append("-"*60)
        for i, pred in enumerate(data['predictions'][:7], 1):
            report.append(f"Day {i}: {format_currency(pred)}")
        report.append("")
    
    report.append("="*60)
    
    return "\n".join(report)

def create_trading_signal(rsi: float, macd: float, sentiment: float, 
                         anomaly_score: float) -> Tuple[str, float]:
    """
    Create trading signal based on multiple indicators
    
    Args:
        rsi: RSI value
        macd: MACD value
        sentiment: Sentiment score
        anomaly_score: Anomaly score
    
    Returns:
        Tuple of (signal, confidence)
    """
    score = 0
    factors = 0
    
    # RSI signal
    if rsi < 30:
        score += 1  # Oversold - buy signal
        factors += 1
    elif rsi > 70:
        score -= 1  # Overbought - sell signal
        factors += 1
    
    # MACD signal
    if macd > 0:
        score += 1  # Bullish
        factors += 1
    elif macd < 0:
        score -= 1  # Bearish
        factors += 1
    
    # Sentiment signal
    if sentiment > 0.2:
        score += 1  # Positive sentiment
        factors += 1
    elif sentiment < -0.2:
        score -= 1  # Negative sentiment
        factors += 1
    
    # Anomaly check
    if anomaly_score > 0.5:
        score -= 1  # Caution due to anomaly
        factors += 1
    
    # Calculate confidence
    if factors == 0:
        confidence = 0.0
    else:
        confidence = abs(score) / factors
    
    # Determine signal
    if score > 0:
        signal = "BUY"
    elif score < 0:
        signal = "SELL"
    else:
        signal = "HOLD"
    
    return signal, confidence

def backtest_strategy(data: pd.DataFrame, signals: pd.Series, 
                     initial_capital: float = 10000) -> Dict:
    """
    Simple backtesting function
    
    Args:
        data: DataFrame with price data
        signals: Series with trading signals (1=buy, -1=sell, 0=hold)
        initial_capital: Initial capital
    
    Returns:
        Dictionary with backtest results
    """
    capital = initial_capital
    position = 0
    trades = []
    portfolio_values = [initial_capital]
    
    for i in range(len(data)):
        price = data['Close'].iloc[i]
        signal = signals.iloc[i]
        
        # Buy signal
        if signal == 1 and position == 0:
            shares = capital / price
            position = shares
            capital = 0
            trades.append({'type': 'buy', 'price': price, 'shares': shares})
        
        # Sell signal
        elif signal == -1 and position > 0:
            capital = position * price
            trades.append({'type': 'sell', 'price': price, 'shares': position})
            position = 0
        
        # Calculate portfolio value
        portfolio_value = capital + (position * price)
        portfolio_values.append(portfolio_value)
    
    # Final liquidation
    if position > 0:
        capital = position * data['Close'].iloc[-1]
        position = 0
    
    final_value = capital
    total_return = ((final_value - initial_capital) / initial_capital) * 100
    
    return {
        'initial_capital': initial_capital,
        'final_value': final_value,
        'total_return': total_return,
        'num_trades': len(trades),
        'trades': trades,
        'portfolio_values': portfolio_values
    }

