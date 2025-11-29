"""
Market Data Collection Module
Fetches real-time data from Yahoo Finance and CoinMarketCap
"""
import yfinance as yf
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from loguru import logger
import ccxt

class MarketDataCollector:
    """Collects market data from various sources"""
    
    def __init__(self, cmc_api_key: Optional[str] = None):
        self.cmc_api_key = cmc_api_key
        self.cmc_base_url = "https://pro-api.coinmarketcap.com/v1"
        self.exchange = ccxt.binance()
        
    def get_stock_data(self, symbol: str, period: str = "1mo", interval: str = "1d") -> pd.DataFrame:
        """
        Fetch stock data from Yahoo Finance
        
        Args:
            symbol: Stock ticker symbol
            period: Data period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            
            if df.empty:
                logger.warning(f"No data found for {symbol}")
                return pd.DataFrame()
            
            # Add technical indicators
            df = self._add_technical_indicators(df)
            df['symbol'] = symbol
            df['asset_type'] = 'stock'
            
            logger.info(f"Successfully fetched {len(df)} records for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching stock data for {symbol}: {e}")
            return pd.DataFrame()
    
    def get_crypto_data(self, symbol: str, period: str = "1mo") -> pd.DataFrame:
        """
        Fetch cryptocurrency data from Binance via CCXT
        
        Args:
            symbol: Crypto symbol (e.g., 'BTC', 'ETH')
            period: Data period
        
        Returns:
            DataFrame with OHLCV data
        """
        try:
            # Convert period to days
            period_map = {
                '1d': 1, '5d': 5, '1mo': 30, '3mo': 90,
                '6mo': 180, '1y': 365
            }
            days = period_map.get(period, 30)
            
            # Fetch OHLCV data
            trading_pair = f"{symbol}/USDT"
            since = int((datetime.now() - timedelta(days=days)).timestamp() * 1000)
            ohlcv = self.exchange.fetch_ohlcv(trading_pair, '1d', since=since)
            
            # Convert to DataFrame
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'Open', 'High', 'Low', 'Close', 'Volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            # Add technical indicators
            df = self._add_technical_indicators(df)
            df['symbol'] = symbol
            df['asset_type'] = 'crypto'
            
            logger.info(f"Successfully fetched {len(df)} records for {symbol}")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching crypto data for {symbol}: {e}")
            return pd.DataFrame()
    
    def get_crypto_metrics(self, symbol: str) -> Dict:
        """
        Fetch additional crypto metrics from CoinMarketCap
        
        Args:
            symbol: Crypto symbol
        
        Returns:
            Dictionary with metrics
        """
        if not self.cmc_api_key:
            logger.warning("CoinMarketCap API key not provided")
            return {}
        
        try:
            headers = {
                'X-CMC_PRO_API_KEY': self.cmc_api_key,
                'Accept': 'application/json'
            }
            
            # Get quotes
            url = f"{self.cmc_base_url}/cryptocurrency/quotes/latest"
            params = {'symbol': symbol}
            response = requests.get(url, headers=headers, params=params)
            data = response.json()
            
            if 'data' in data and symbol in data['data']:
                crypto_data = data['data'][symbol]
                quote = crypto_data['quote']['USD']
                
                metrics = {
                    'price': quote['price'],
                    'volume_24h': quote['volume_24h'],
                    'volume_change_24h': quote['volume_change_24h'],
                    'percent_change_1h': quote['percent_change_1h'],
                    'percent_change_24h': quote['percent_change_24h'],
                    'percent_change_7d': quote['percent_change_7d'],
                    'market_cap': quote['market_cap'],
                    'market_cap_dominance': quote['market_cap_dominance'],
                    'circulating_supply': crypto_data['circulating_supply'],
                    'total_supply': crypto_data['total_supply'],
                    'max_supply': crypto_data['max_supply']
                }
                
                logger.info(f"Successfully fetched metrics for {symbol}")
                return metrics
            
            return {}
            
        except Exception as e:
            logger.error(f"Error fetching crypto metrics for {symbol}: {e}")
            return {}
    
    def _add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators to the dataframe"""
        try:
            # Moving Averages
            df['SMA_20'] = df['Close'].rolling(window=20).mean()
            df['SMA_50'] = df['Close'].rolling(window=50).mean()
            df['EMA_12'] = df['Close'].ewm(span=12, adjust=False).mean()
            df['EMA_26'] = df['Close'].ewm(span=26, adjust=False).mean()
            
            # MACD
            df['MACD'] = df['EMA_12'] - df['EMA_26']
            df['MACD_Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
            df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']
            
            # RSI
            delta = df['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['RSI'] = 100 - (100 / (1 + rs))
            
            # Bollinger Bands
            df['BB_Middle'] = df['Close'].rolling(window=20).mean()
            bb_std = df['Close'].rolling(window=20).std()
            df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
            df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)
            
            # Volume indicators
            df['Volume_SMA'] = df['Volume'].rolling(window=20).mean()
            df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA']
            
            # Price changes
            df['Price_Change'] = df['Close'].pct_change()
            df['Price_Change_7d'] = df['Close'].pct_change(periods=7)
            
            # Volatility
            df['Volatility'] = df['Price_Change'].rolling(window=20).std()
            
            return df
            
        except Exception as e:
            logger.error(f"Error adding technical indicators: {e}")
            return df
    
    def get_batch_data(self, symbols: List[str], asset_type: str = 'stock') -> Dict[str, pd.DataFrame]:
        """
        Fetch data for multiple symbols
        
        Args:
            symbols: List of symbols
            asset_type: 'stock' or 'crypto'
        
        Returns:
            Dictionary mapping symbols to DataFrames
        """
        data = {}
        for symbol in symbols:
            if asset_type == 'stock':
                df = self.get_stock_data(symbol)
            else:
                df = self.get_crypto_data(symbol)
            
            if not df.empty:
                data[symbol] = df
        
        logger.info(f"Fetched data for {len(data)}/{len(symbols)} {asset_type} symbols")
        return data

