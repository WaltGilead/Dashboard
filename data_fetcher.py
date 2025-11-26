import yfinance as yf
import pandas as pd
from fredapi import Fred
import pandas as pd
# import pandas_datareader.data as web # Removed due to Python 3.12 incompatibility
import logging
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataFetcher:
    def __init__(self):
        self.tickers = {
            # Major Stocks
            'AAPL': 'AAPL',
            'GOOGL': 'GOOGL',
            'MSFT': 'MSFT',
            'TSLA': 'TSLA',
            'AMZN': 'AMZN',
            # Market Indices & Commodities
            'BTC/USD': 'BTC-USD',
            'US30': '^DJI',
            'US100': '^NDX', 
            'XAU/USD': 'GC=F', 
            'VIX': '^VIX',
            'DXY': 'DX-Y.NYB' 
        }
        
    def fetch_market_data(self, period="1mo", interval="1d"):
        """
        Fetches historical market data for all tracked tickers.
        """
        data = {}
        for name, symbol in self.tickers.items():
            try:
                logger.info(f"Fetching {interval} data for {name} ({symbol})...")
                ticker = yf.Ticker(symbol)
                history = ticker.history(period=period, interval=interval)
                
                if history.empty:
                    logger.warning(f"No data found for {name} ({symbol})")
                    continue
                    
                # Calculate some basic stats to ensure data quality
                history['Returns'] = history['Close'].pct_change()
                data[name] = history
                
            except Exception as e:
                logger.error(f"Error fetching data for {name}: {e}")
                
        return data

    def fetch_multi_timeframe_data(self):
        """
        Fetches 1h and 1d data for all tickers.
        Returns a dict: {'1h': {ticker: df}, '1d': {ticker: df}}
        """
        data = {'1h': {}, '1d': {}}
        
        for ticker_name, ticker_symbol in self.tickers.items():
            try:
                # 1 Hour Data
                # Note: yfinance limitation, 1h data only available for last 730 days. 
                # We fetch 1mo to be safe and fast.
                df_1h = yf.download(ticker_symbol, period="1mo", interval="60m", progress=False)
                if not df_1h.empty:
                    if isinstance(df_1h.columns, pd.MultiIndex):
                        df_1h.columns = df_1h.columns.get_level_values(0)
                    data['1h'][ticker_name] = df_1h
                
                # Daily Data
                df_1d = yf.download(ticker_symbol, period="1y", interval="1d", progress=False)
                if not df_1d.empty:
                    if isinstance(df_1d.columns, pd.MultiIndex):
                        df_1d.columns = df_1d.columns.get_level_values(0)
                    data['1d'][ticker_name] = df_1d
                    
            except Exception as e:
                logger.error(f"Error fetching MTF data for {ticker_name}: {e}")
                
        return data

    def fetch_latest_price(self):
        """
        Fetches the latest price for all tickers.
        """
        prices = {}
        for name, symbol in self.tickers.items():
            try:
                ticker = yf.Ticker(symbol)
                # Try fast_info first
                if hasattr(ticker, 'fast_info') and ticker.fast_info.last_price:
                     prices[name] = ticker.fast_info.last_price
                else:
                    # Fallback to history
                    history = ticker.history(period="1d")
                    if not history.empty:
                        prices[name] = history['Close'].iloc[-1]
                    else:
                         prices[name] = None
            except Exception as e:
                logger.error(f"Error fetching price for {name}: {e}")
                prices[name] = None
        return prices

    def fetch_news(self):
        """
        Fetches news for the tickers.
import yfinance as yf
import pandas as pd
from fredapi import Fred
import pandas as pd
# import pandas_datareader.data as web # Removed due to Python 3.12 incompatibility
import logging
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataFetcher:
    def __init__(self):
        self.tickers = {
            # Major Stocks
            'AAPL': 'AAPL',
            'GOOGL': 'GOOGL',
            'MSFT': 'MSFT',
            'TSLA': 'TSLA',
            'AMZN': 'AMZN',
            # Market Indices & Commodities
            'BTC/USD': 'BTC-USD',
            'US30': '^DJI',
            'US100': '^NDX', 
            'XAU/USD': 'GC=F', 
            'VIX': '^VIX',
            'DXY': 'DX-Y.NYB' 
        }
        
    def fetch_market_data(self, period="1mo", interval="1d"):
        """
        Fetches historical market data for all tracked tickers.
        """
        data = {}
        for name, symbol in self.tickers.items():
            try:
                logger.info(f"Fetching {interval} data for {name} ({symbol})...")
                ticker = yf.Ticker(symbol)
                history = ticker.history(period=period, interval=interval)
                
                if history.empty:
                    logger.warning(f"No data found for {name} ({symbol})")
                    continue
                    
                # Calculate some basic stats to ensure data quality
                history['Returns'] = history['Close'].pct_change()
                data[name] = history
                
            except Exception as e:
                logger.error(f"Error fetching data for {name}: {e}")
                
        return data

    def fetch_multi_timeframe_data(self):
        """
        Fetches 1h and 1d data for all tickers.
        Returns a dict: {'1h': {ticker: df}, '1d': {ticker: df}}
        """
        data = {'1h': {}, '1d': {}}
        
        for ticker_name, ticker_symbol in self.tickers.items():
            try:
                # 1 Hour Data
                # Note: yfinance limitation, 1h data only available for last 730 days. 
                # We fetch 1mo to be safe and fast.
                df_1h = yf.download(ticker_symbol, period="1mo", interval="60m", progress=False)
                if not df_1h.empty:
                    if isinstance(df_1h.columns, pd.MultiIndex):
                        df_1h.columns = df_1h.columns.get_level_values(0)
                    data['1h'][ticker_name] = df_1h
                
                # Daily Data
                df_1d = yf.download(ticker_symbol, period="1y", interval="1d", progress=False)
                if not df_1d.empty:
                    if isinstance(df_1d.columns, pd.MultiIndex):
                        df_1d.columns = df_1d.columns.get_level_values(0)
                    data['1d'][ticker_name] = df_1d
                    
            except Exception as e:
                logger.error(f"Error fetching MTF data for {ticker_name}: {e}")
                
        return data

    def fetch_latest_price(self):
        """
        Fetches the latest price for all tickers.
        """
        prices = {}
        for name, symbol in self.tickers.items():
            try:
                ticker = yf.Ticker(symbol)
                # Try fast_info first
                if hasattr(ticker, 'fast_info') and ticker.fast_info.last_price:
                     prices[name] = ticker.fast_info.last_price
                else:
                    # Fallback to history
                    history = ticker.history(period="1d")
                    if not history.empty:
                        prices[name] = history['Close'].iloc[-1]
                    else:
                         prices[name] = None
            except Exception as e:
                logger.error(f"Error fetching price for {name}: {e}")
                prices[name] = None
        return prices

    def fetch_news(self):
        """
        Fetches news for the tickers.
        """
        all_news = []
        for name, symbol in self.tickers.items():
            try:
                ticker = yf.Ticker(symbol)
                news = ticker.news
                
                for item in news:
                    # Handle different yfinance news formats
                    title = item.get('title')
                    if not title:
                        # Try 'content' or other keys if title is missing
                        title = item.get('content', {}).get('title')
                        
                    if title:
                        all_news.append({
                            'title': title,
                            'link': item.get('link'),
                            'publisher': item.get('publisher'),
                            'related_ticker': name,
                            'published': item.get('providerPublishTime')
                        })
            except Exception as e:
                logger.error(f"Error fetching news for {name}: {e}")
        return all_news

    def fetch_economic_data(self):
        """
        Fetches macro-economic data using FRED. Falls back to IRX proxy if fredapi unavailable.
        Returns a dict with keys 'CPI', 'Unemployment', 'FedFunds' (each a DataFrame with a 'Close' column).
        """
        econ_data = {}
        fred = None
        try:
            fred = Fred()
        except Exception as e:
            logger.warning(f"fredapi not configured or API key missing: {e}")

        if fred:
            # CPI
            try:
                logger.info("Fetching CPI (CPIAUCSL) from FRED...")
                cpi_series = fred.get_series('CPIAUCSL')
                econ_data['CPI'] = pd.DataFrame(cpi_series, columns=['Close'])
            except Exception as e:
                logger.error(f"Error fetching CPI: {e}")
            # Unemployment
            try:
                logger.info("Fetching Unemployment (UNRATE) from FRED...")
                unemp_series = fred.get_series('UNRATE')
                econ_data['Unemployment'] = pd.DataFrame(unemp_series, columns=['Close'])
            except Exception as e:
                logger.error(f"Error fetching Unemployment: {e}")
            # Fed Funds
            try:
                logger.info("Fetching Fed Funds Rate (FEDFUNDS) from FRED...")
                fed_series = fred.get_series('FEDFUNDS')
                econ_data['FedFunds'] = pd.DataFrame(fed_series, columns=['Close'])
            except Exception as e:
                logger.error(f"Error fetching Fed Funds: {e}")
        else:
            # Fallback to IRX proxy via yfinance
            try:
                logger.info("Fetching Interest Rate Proxy (^IRX) from Yahoo Finance as fallback...")
                ticker = yf.Ticker("^IRX")
                hist = ticker.history(period="2y")
                if not hist.empty:
                    econ_data['FedFunds'] = hist[['Close']]
            except Exception as e:
                logger.error(f"Error fetching IRX proxy: {e}")

        return econ_data
