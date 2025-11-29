"""
Sentiment Analysis Module
Analyzes market sentiment from social media and news sources
"""
import re
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from loguru import logger

try:
    import tweepy
    TWITTER_AVAILABLE = True
except ImportError:
    TWITTER_AVAILABLE = False
    logger.warning("Tweepy not available. Twitter sentiment analysis disabled.")

try:
    import praw
    REDDIT_AVAILABLE = True
except ImportError:
    REDDIT_AVAILABLE = False
    logger.warning("PRAW not available. Reddit sentiment analysis disabled.")

from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import requests

class SentimentAnalyzer:
    """Analyzes sentiment from various sources"""
    
    def __init__(self, twitter_config: Optional[Dict] = None, reddit_config: Optional[Dict] = None):
        """
        Initialize sentiment analyzer
        
        Args:
            twitter_config: Twitter API credentials
            reddit_config: Reddit API credentials
        """
        self.vader = SentimentIntensityAnalyzer()
        self.twitter_api = None
        self.reddit_api = None
        
        # Initialize Twitter API
        if TWITTER_AVAILABLE and twitter_config:
            try:
                auth = tweepy.OAuthHandler(
                    twitter_config.get('api_key'),
                    twitter_config.get('api_secret')
                )
                auth.set_access_token(
                    twitter_config.get('access_token'),
                    twitter_config.get('access_secret')
                )
                self.twitter_api = tweepy.API(auth, wait_on_rate_limit=True)
                logger.info("Twitter API initialized")
            except Exception as e:
                logger.error(f"Error initializing Twitter API: {e}")
        
        # Initialize Reddit API
        if REDDIT_AVAILABLE and reddit_config:
            try:
                self.reddit_api = praw.Reddit(
                    client_id=reddit_config.get('client_id'),
                    client_secret=reddit_config.get('client_secret'),
                    user_agent=reddit_config.get('user_agent')
                )
                logger.info("Reddit API initialized")
            except Exception as e:
                logger.error(f"Error initializing Reddit API: {e}")
    
    def clean_text(self, text: str) -> str:
        """Clean and preprocess text"""
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        # Remove mentions and hashtags
        text = re.sub(r'@\w+|#\w+', '', text)
        # Remove special characters
        text = re.sub(r'[^\w\s]', '', text)
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text.lower()
    
    def analyze_text_sentiment(self, text: str) -> Dict:
        """
        Analyze sentiment of a single text
        
        Args:
            text: Text to analyze
        
        Returns:
            Dictionary with sentiment scores
        """
        cleaned_text = self.clean_text(text)
        
        # VADER sentiment
        vader_scores = self.vader.polarity_scores(cleaned_text)
        
        # TextBlob sentiment
        blob = TextBlob(cleaned_text)
        textblob_polarity = blob.sentiment.polarity
        textblob_subjectivity = blob.sentiment.subjectivity
        
        # Combined sentiment score
        combined_score = (vader_scores['compound'] + textblob_polarity) / 2
        
        # Classify sentiment
        if combined_score >= 0.05:
            sentiment = 'positive'
        elif combined_score <= -0.05:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        return {
            'vader_compound': vader_scores['compound'],
            'vader_positive': vader_scores['pos'],
            'vader_negative': vader_scores['neg'],
            'vader_neutral': vader_scores['neu'],
            'textblob_polarity': textblob_polarity,
            'textblob_subjectivity': textblob_subjectivity,
            'combined_score': combined_score,
            'sentiment': sentiment
        }
    
    def get_twitter_sentiment(self, query: str, count: int = 100) -> Dict:
        """
        Get sentiment from Twitter
        
        Args:
            query: Search query (e.g., '$BTC', 'Bitcoin')
            count: Number of tweets to analyze
        
        Returns:
            Dictionary with aggregated sentiment
        """
        if not self.twitter_api:
            logger.warning("Twitter API not initialized")
            return self._empty_sentiment_result()
        
        try:
            tweets = tweepy.Cursor(
                self.twitter_api.search_tweets,
                q=query,
                lang='en',
                tweet_mode='extended'
            ).items(count)
            
            sentiments = []
            tweet_texts = []
            
            for tweet in tweets:
                text = tweet.full_text if hasattr(tweet, 'full_text') else tweet.text
                sentiment = self.analyze_text_sentiment(text)
                sentiments.append(sentiment)
                tweet_texts.append(text)
            
            if not sentiments:
                return self._empty_sentiment_result()
            
            # Aggregate sentiments
            result = self._aggregate_sentiments(sentiments)
            result['source'] = 'twitter'
            result['query'] = query
            result['sample_size'] = len(sentiments)
            result['sample_texts'] = tweet_texts[:5]  # First 5 tweets as examples
            
            logger.info(f"Analyzed {len(sentiments)} tweets for {query}")
            return result
            
        except Exception as e:
            logger.error(f"Error fetching Twitter sentiment: {e}")
            return self._empty_sentiment_result()
    
    def get_reddit_sentiment(self, subreddit: str, query: str, limit: int = 100) -> Dict:
        """
        Get sentiment from Reddit
        
        Args:
            subreddit: Subreddit name (e.g., 'cryptocurrency', 'wallstreetbets')
            query: Search query
            limit: Number of posts/comments to analyze
        
        Returns:
            Dictionary with aggregated sentiment
        """
        if not self.reddit_api:
            logger.warning("Reddit API not initialized")
            return self._empty_sentiment_result()
        
        try:
            subreddit_obj = self.reddit_api.subreddit(subreddit)
            posts = subreddit_obj.search(query, limit=limit, sort='relevance', time_filter='week')
            
            sentiments = []
            post_texts = []
            
            for post in posts:
                # Analyze post title and body
                text = f"{post.title} {post.selftext}"
                sentiment = self.analyze_text_sentiment(text)
                sentiments.append(sentiment)
                post_texts.append(post.title)
                
                # Analyze top comments
                post.comments.replace_more(limit=0)
                for comment in post.comments[:5]:
                    if hasattr(comment, 'body'):
                        comment_sentiment = self.analyze_text_sentiment(comment.body)
                        sentiments.append(comment_sentiment)
            
            if not sentiments:
                return self._empty_sentiment_result()
            
            # Aggregate sentiments
            result = self._aggregate_sentiments(sentiments)
            result['source'] = 'reddit'
            result['subreddit'] = subreddit
            result['query'] = query
            result['sample_size'] = len(sentiments)
            result['sample_texts'] = post_texts[:5]
            
            logger.info(f"Analyzed {len(sentiments)} Reddit posts/comments for {query}")
            return result
            
        except Exception as e:
            logger.error(f"Error fetching Reddit sentiment: {e}")
            return self._empty_sentiment_result()
    
    def get_news_sentiment(self, symbol: str) -> Dict:
        """
        Get sentiment from financial news (using free NewsAPI alternative)
        
        Args:
            symbol: Stock/crypto symbol
        
        Returns:
            Dictionary with aggregated sentiment
        """
        try:
            # Use a simple news scraping approach or mock data
            # In production, integrate with NewsAPI, Alpha Vantage, or similar
            
            # For demonstration, return simulated sentiment
            logger.info(f"Fetching news sentiment for {symbol}")
            
            # This is a placeholder - integrate with actual news API
            return {
                'avg_sentiment': 0.0,
                'positive_ratio': 0.33,
                'negative_ratio': 0.33,
                'neutral_ratio': 0.34,
                'source': 'news',
                'symbol': symbol,
                'sample_size': 0
            }
            
        except Exception as e:
            logger.error(f"Error fetching news sentiment: {e}")
            return self._empty_sentiment_result()
    
    def get_comprehensive_sentiment(self, symbol: str, asset_type: str = 'stock') -> Dict:
        """
        Get comprehensive sentiment from all sources
        
        Args:
            symbol: Symbol to analyze
            asset_type: 'stock' or 'crypto'
        
        Returns:
            Dictionary with comprehensive sentiment analysis
        """
        results = {
            'symbol': symbol,
            'asset_type': asset_type,
            'timestamp': datetime.now().isoformat(),
            'sources': {}
        }
        
        # Prepare search queries
        if asset_type == 'crypto':
            twitter_query = f"${symbol} OR {symbol}"
            reddit_subreddit = 'cryptocurrency'
        else:
            twitter_query = f"${symbol}"
            reddit_subreddit = 'wallstreetbets'
        
        # Get Twitter sentiment
        if self.twitter_api:
            twitter_sentiment = self.get_twitter_sentiment(twitter_query, count=100)
            results['sources']['twitter'] = twitter_sentiment
        
        # Get Reddit sentiment
        if self.reddit_api:
            reddit_sentiment = self.get_reddit_sentiment(reddit_subreddit, symbol, limit=50)
            results['sources']['reddit'] = reddit_sentiment
        
        # Get news sentiment
        news_sentiment = self.get_news_sentiment(symbol)
        results['sources']['news'] = news_sentiment
        
        # Calculate overall sentiment
        all_sentiments = []
        for source, data in results['sources'].items():
            if data.get('avg_sentiment') is not None:
                all_sentiments.append(data['avg_sentiment'])
        
        if all_sentiments:
            results['overall_sentiment'] = np.mean(all_sentiments)
            results['sentiment_std'] = np.std(all_sentiments)
            
            # Classify overall sentiment
            if results['overall_sentiment'] >= 0.1:
                results['overall_classification'] = 'bullish'
            elif results['overall_sentiment'] <= -0.1:
                results['overall_classification'] = 'bearish'
            else:
                results['overall_classification'] = 'neutral'
        else:
            results['overall_sentiment'] = 0.0
            results['sentiment_std'] = 0.0
            results['overall_classification'] = 'neutral'
        
        logger.info(f"Comprehensive sentiment for {symbol}: {results['overall_classification']}")
        return results
    
    def _aggregate_sentiments(self, sentiments: List[Dict]) -> Dict:
        """Aggregate multiple sentiment analyses"""
        if not sentiments:
            return self._empty_sentiment_result()
        
        combined_scores = [s['combined_score'] for s in sentiments]
        sentiment_counts = {'positive': 0, 'negative': 0, 'neutral': 0}
        
        for s in sentiments:
            sentiment_counts[s['sentiment']] += 1
        
        total = len(sentiments)
        
        return {
            'avg_sentiment': np.mean(combined_scores),
            'sentiment_std': np.std(combined_scores),
            'median_sentiment': np.median(combined_scores),
            'positive_ratio': sentiment_counts['positive'] / total,
            'negative_ratio': sentiment_counts['negative'] / total,
            'neutral_ratio': sentiment_counts['neutral'] / total,
            'sentiment_distribution': sentiment_counts
        }
    
    def _empty_sentiment_result(self) -> Dict:
        """Return empty sentiment result"""
        return {
            'avg_sentiment': 0.0,
            'sentiment_std': 0.0,
            'median_sentiment': 0.0,
            'positive_ratio': 0.0,
            'negative_ratio': 0.0,
            'neutral_ratio': 0.0,
            'sample_size': 0
        }
    
    def calculate_sentiment_trend(self, historical_sentiments: List[Dict]) -> Dict:
        """
        Calculate sentiment trend over time
        
        Args:
            historical_sentiments: List of sentiment results with timestamps
        
        Returns:
            Dictionary with trend analysis
        """
        if len(historical_sentiments) < 2:
            return {'trend': 'insufficient_data', 'change': 0.0}
        
        # Sort by timestamp
        sorted_sentiments = sorted(historical_sentiments, key=lambda x: x.get('timestamp', ''))
        
        # Extract sentiment scores
        scores = [s.get('overall_sentiment', 0.0) for s in sorted_sentiments]
        
        # Calculate trend
        recent_avg = np.mean(scores[-3:]) if len(scores) >= 3 else scores[-1]
        older_avg = np.mean(scores[:3]) if len(scores) >= 3 else scores[0]
        
        change = recent_avg - older_avg
        
        if change > 0.1:
            trend = 'improving'
        elif change < -0.1:
            trend = 'declining'
        else:
            trend = 'stable'
        
        return {
            'trend': trend,
            'change': change,
            'recent_avg': recent_avg,
            'older_avg': older_avg
        }

