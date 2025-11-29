"""
Dashboard Application
Interactive web dashboard for real-time market monitoring
"""
import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from config import Config
from src.data_collection.market_data import MarketDataCollector
from src.models.anomaly_detector import AnomalyDetector
from src.models.predictor import PricePredictor
from src.sentiment.sentiment_analyzer import SentimentAnalyzer
from src.agent.market_agent import MarketAgent

# Initialize Dash app
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.CYBORG],
    suppress_callback_exceptions=True
)

# Global state (in production, use Redis or similar)
class AppState:
    def __init__(self):
        self.market_data = {}
        self.anomaly_results = {}
        self.predictions = {}
        self.sentiment_data = {}
        self.last_update = None

state = AppState()

# Layout
app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H1("🤖 AI-Driven Stock & Crypto Analyst", className="text-center mb-4"),
            html.P("Real-time market monitoring with anomaly detection and sentiment analysis",
                   className="text-center text-muted")
        ])
    ]),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Select Asset", className="card-title"),
                    dcc.Dropdown(
                        id='asset-dropdown',
                        options=[
                            {'label': f'📈 {s}', 'value': f'stock_{s}'} for s in Config.STOCK_SYMBOLS
                        ] + [
                            {'label': f'₿ {s}', 'value': f'crypto_{s}'} for s in Config.CRYPTO_SYMBOLS
                        ],
                        value='stock_AAPL',
                        className="mb-2"
                    ),
                    dbc.Button("Refresh Data", id="refresh-btn", color="primary", className="w-100")
                ])
            ], className="mb-3")
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Market Overview", className="card-title"),
                    html.Div(id="market-overview")
                ])
            ], className="mb-3")
        ], width=9)
    ]),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Price Chart with Anomalies", className="card-title"),
                    dcc.Graph(id='price-chart', config={'displayModeBar': False})
                ])
            ], className="mb-3")
        ], width=8),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Risk Alerts", className="card-title"),
                    html.Div(id="alerts-panel")
                ])
            ], className="mb-3")
        ], width=4)
    ]),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Technical Indicators", className="card-title"),
                    dcc.Graph(id='indicators-chart', config={'displayModeBar': False})
                ])
            ], className="mb-3")
        ], width=6),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Sentiment Analysis", className="card-title"),
                    dcc.Graph(id='sentiment-chart', config={'displayModeBar': False})
                ])
            ], className="mb-3")
        ], width=6)
    ]),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Price Prediction", className="card-title"),
                    dcc.Graph(id='prediction-chart', config={'displayModeBar': False})
                ])
            ], className="mb-3")
        ], width=6),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Anomaly Detection", className="card-title"),
                    dcc.Graph(id='anomaly-chart', config={'displayModeBar': False})
                ])
            ], className="mb-3")
        ], width=6)
    ]),
    
    # Auto-refresh interval
    dcc.Interval(
        id='interval-component',
        interval=Config.UPDATE_INTERVAL * 1000,  # milliseconds
        n_intervals=0
    ),
    
    # Store for data
    dcc.Store(id='data-store')
    
], fluid=True, style={'backgroundColor': '#1a1a1a'})

@app.callback(
    Output('data-store', 'data'),
    [Input('refresh-btn', 'n_clicks'),
     Input('interval-component', 'n_intervals')],
    [State('asset-dropdown', 'value')]
)
def update_data(n_clicks, n_intervals, selected_asset):
    """Update market data"""
    if not selected_asset:
        return {}
    
    asset_type, symbol = selected_asset.split('_')
    
    # Collect data
    collector = MarketDataCollector(Config.COINMARKETCAP_API_KEY)
    
    if asset_type == 'stock':
        df = collector.get_stock_data(symbol, period='3mo')
    else:
        df = collector.get_crypto_data(symbol, period='3mo')
    
    if df.empty:
        return {'error': 'No data available'}
    
    # Store in state
    state.market_data[symbol] = df
    state.last_update = datetime.now()
    
    # Detect anomalies
    detector = AnomalyDetector()
    detector.train_isolation_forest(df)
    anomaly_results = detector.detect_anomalies(df)
    state.anomaly_results[symbol] = anomaly_results
    
    # Make predictions
    if len(df) >= 60:
        predictor = PricePredictor()
        predictor.train(df, epochs=20)
        predictions, confidence = predictor.predict(df)
        state.predictions[symbol] = {
            'predictions': predictions.tolist() if len(predictions) > 0 else [],
            'confidence': confidence
        }
    
    return {
        'symbol': symbol,
        'asset_type': asset_type,
        'last_update': state.last_update.isoformat()
    }

@app.callback(
    Output('market-overview', 'children'),
    [Input('data-store', 'data')],
    [State('asset-dropdown', 'value')]
)
def update_market_overview(data, selected_asset):
    """Update market overview panel"""
    if not data or not selected_asset:
        return html.P("Select an asset and click Refresh")
    
    asset_type, symbol = selected_asset.split('_')
    
    if symbol not in state.market_data:
        return html.P("Loading...")
    
    df = state.market_data[symbol]
    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else latest
    
    price_change = ((latest['Close'] - prev['Close']) / prev['Close']) * 100
    color = "success" if price_change >= 0 else "danger"
    arrow = "↑" if price_change >= 0 else "↓"
    
    return dbc.Row([
        dbc.Col([
            html.H3(f"${latest['Close']:.2f}", className="mb-0"),
            html.P(f"{arrow} {abs(price_change):.2f}%", className=f"text-{color} mb-0")
        ], width=2),
        dbc.Col([
            html.P("Volume", className="text-muted mb-0"),
            html.H6(f"{latest['Volume']:,.0f}")
        ], width=2),
        dbc.Col([
            html.P("RSI", className="text-muted mb-0"),
            html.H6(f"{latest['RSI']:.1f}" if 'RSI' in latest else "N/A")
        ], width=2),
        dbc.Col([
            html.P("Volatility", className="text-muted mb-0"),
            html.H6(f"{latest['Volatility']*100:.2f}%" if 'Volatility' in latest else "N/A")
        ], width=2),
        dbc.Col([
            html.P("MACD", className="text-muted mb-0"),
            html.H6(f"{latest['MACD']:.2f}" if 'MACD' in latest else "N/A")
        ], width=2),
        dbc.Col([
            html.P("Last Update", className="text-muted mb-0"),
            html.H6(state.last_update.strftime("%H:%M:%S") if state.last_update else "N/A")
        ], width=2)
    ])

@app.callback(
    Output('price-chart', 'figure'),
    [Input('data-store', 'data')],
    [State('asset-dropdown', 'value')]
)
def update_price_chart(data, selected_asset):
    """Update price chart with anomalies"""
    if not data or not selected_asset:
        return go.Figure()
    
    asset_type, symbol = selected_asset.split('_')
    
    if symbol not in state.market_data:
        return go.Figure()
    
    df = state.market_data[symbol].copy()
    df.reset_index(inplace=True)
    
    fig = go.Figure()
    
    # Candlestick chart
    fig.add_trace(go.Candlestick(
        x=df.index if 'timestamp' not in df.columns else df['timestamp'],
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name='Price'
    ))
    
    # Add moving averages
    if 'SMA_20' in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index if 'timestamp' not in df.columns else df['timestamp'],
            y=df['SMA_20'],
            name='SMA 20',
            line=dict(color='orange', width=1)
        ))
    
    if 'SMA_50' in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index if 'timestamp' not in df.columns else df['timestamp'],
            y=df['SMA_50'],
            name='SMA 50',
            line=dict(color='blue', width=1)
        ))
    
    # Mark anomalies
    if symbol in state.anomaly_results:
        anomaly_data = state.anomaly_results[symbol]
        if anomaly_data.get('combined') is not None:
            anomalies = anomaly_data['combined']
            anomaly_indices = np.where(anomalies == -1)[0]
            
            if len(anomaly_indices) > 0:
                # Adjust indices to match dataframe length
                start_idx = len(df) - len(anomalies)
                if start_idx >= 0:
                    adjusted_indices = anomaly_indices + start_idx
                    anomaly_prices = df.iloc[adjusted_indices]['High'] * 1.02
                    
                    fig.add_trace(go.Scatter(
                        x=adjusted_indices,
                        y=anomaly_prices,
                        mode='markers',
                        name='Anomaly',
                        marker=dict(color='red', size=10, symbol='triangle-down')
                    ))
    
    fig.update_layout(
        template='plotly_dark',
        xaxis_title='Date',
        yaxis_title='Price ($)',
        hovermode='x unified',
        height=400
    )
    
    return fig

@app.callback(
    Output('indicators-chart', 'figure'),
    [Input('data-store', 'data')],
    [State('asset-dropdown', 'value')]
)
def update_indicators_chart(data, selected_asset):
    """Update technical indicators chart"""
    if not data or not selected_asset:
        return go.Figure()
    
    asset_type, symbol = selected_asset.split('_')
    
    if symbol not in state.market_data:
        return go.Figure()
    
    df = state.market_data[symbol].copy()
    df.reset_index(inplace=True)
    
    fig = go.Figure()
    
    # RSI
    if 'RSI' in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df['RSI'],
            name='RSI',
            line=dict(color='cyan')
        ))
        
        # Overbought/Oversold lines
        fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought")
        fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold")
    
    fig.update_layout(
        template='plotly_dark',
        xaxis_title='Date',
        yaxis_title='RSI',
        height=300
    )
    
    return fig

@app.callback(
    Output('sentiment-chart', 'figure'),
    [Input('data-store', 'data')],
    [State('asset-dropdown', 'value')]
)
def update_sentiment_chart(data, selected_asset):
    """Update sentiment chart"""
    if not data or not selected_asset:
        return go.Figure()
    
    # Create sample sentiment data
    sentiment_data = {
        'Source': ['Twitter', 'Reddit', 'News'],
        'Sentiment': [0.3, 0.1, -0.2],
        'Volume': [1500, 800, 300]
    }
    
    df_sentiment = pd.DataFrame(sentiment_data)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=df_sentiment['Source'],
        y=df_sentiment['Sentiment'],
        marker_color=['green' if s > 0 else 'red' for s in df_sentiment['Sentiment']],
        text=[f"{s:+.2f}" for s in df_sentiment['Sentiment']],
        textposition='outside'
    ))
    
    fig.update_layout(
        template='plotly_dark',
        xaxis_title='Source',
        yaxis_title='Sentiment Score',
        height=300,
        yaxis=dict(range=[-1, 1])
    )
    
    return fig

@app.callback(
    Output('prediction-chart', 'figure'),
    [Input('data-store', 'data')],
    [State('asset-dropdown', 'value')]
)
def update_prediction_chart(data, selected_asset):
    """Update prediction chart"""
    if not data or not selected_asset:
        return go.Figure()
    
    asset_type, symbol = selected_asset.split('_')
    
    if symbol not in state.market_data:
        return go.Figure()
    
    df = state.market_data[symbol].copy()
    df.reset_index(inplace=True)
    
    fig = go.Figure()
    
    # Historical prices
    fig.add_trace(go.Scatter(
        x=df.index[-30:],
        y=df['Close'].tail(30),
        name='Historical',
        line=dict(color='white')
    ))
    
    # Predictions
    if symbol in state.predictions and state.predictions[symbol]['predictions']:
        predictions = state.predictions[symbol]['predictions']
        confidence = state.predictions[symbol]['confidence']
        
        future_indices = list(range(len(df), len(df) + len(predictions)))
        
        fig.add_trace(go.Scatter(
            x=future_indices,
            y=predictions,
            name=f'Prediction (Conf: {confidence:.1%})',
            line=dict(color='yellow', dash='dash')
        ))
    
    fig.update_layout(
        template='plotly_dark',
        xaxis_title='Time',
        yaxis_title='Price ($)',
        height=300
    )
    
    return fig

@app.callback(
    Output('anomaly-chart', 'figure'),
    [Input('data-store', 'data')],
    [State('asset-dropdown', 'value')]
)
def update_anomaly_chart(data, selected_asset):
    """Update anomaly detection chart"""
    if not data or not selected_asset:
        return go.Figure()
    
    asset_type, symbol = selected_asset.split('_')
    
    if symbol not in state.anomaly_results:
        return go.Figure()
    
    anomaly_data = state.anomaly_results[symbol]
    
    fig = go.Figure()
    
    if anomaly_data.get('anomaly_score') is not None:
        scores = anomaly_data['anomaly_score']
        
        fig.add_trace(go.Scatter(
            x=list(range(len(scores))),
            y=scores,
            name='Anomaly Score',
            fill='tozeroy',
            line=dict(color='red')
        ))
        
        fig.add_hline(y=0.5, line_dash="dash", line_color="yellow", 
                     annotation_text="Threshold")
    
    fig.update_layout(
        template='plotly_dark',
        xaxis_title='Time',
        yaxis_title='Anomaly Score',
        height=300,
        yaxis=dict(range=[0, 1])
    )
    
    return fig

@app.callback(
    Output('alerts-panel', 'children'),
    [Input('data-store', 'data')],
    [State('asset-dropdown', 'value')]
)
def update_alerts_panel(data, selected_asset):
    """Update alerts panel"""
    if not data or not selected_asset:
        return html.P("No alerts", className="text-muted")
    
    asset_type, symbol = selected_asset.split('_')
    
    # Generate sample alerts
    alerts = []
    
    if symbol in state.anomaly_results:
        anomaly_data = state.anomaly_results[symbol]
        if anomaly_data.get('anomaly_score') is not None:
            recent_score = np.mean(anomaly_data['anomaly_score'][-5:])
            if recent_score > 0.5:
                alerts.append({
                    'type': 'warning',
                    'message': f'Anomaly detected in {symbol}',
                    'time': 'Just now'
                })
    
    if symbol in state.market_data:
        df = state.market_data[symbol]
        if 'Volatility' in df.columns:
            recent_vol = df['Volatility'].tail(5).mean()
            if recent_vol > 0.05:
                alerts.append({
                    'type': 'info',
                    'message': f'High volatility: {recent_vol*100:.1f}%',
                    'time': '5 min ago'
                })
    
    if not alerts:
        return html.P("✅ No alerts - All systems normal", className="text-success")
    
    alert_components = []
    for alert in alerts:
        color = 'warning' if alert['type'] == 'warning' else 'info'
        alert_components.append(
            dbc.Alert([
                html.Strong(alert['message']),
                html.Br(),
                html.Small(alert['time'], className="text-muted")
            ], color=color, className="mb-2")
        )
    
    return html.Div(alert_components)

def run_dashboard(host='0.0.0.0', port=8050, debug=True):
    """Run the dashboard"""
    app.run(host=host, port=port, debug=debug)

if __name__ == '__main__':
    run_dashboard(
        host=Config.DASH_HOST,
        port=Config.DASH_PORT,
        debug=Config.DASH_DEBUG
    )

