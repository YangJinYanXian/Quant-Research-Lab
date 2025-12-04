import ccxt
import pandas as pd
import os
from datetime import datetime

def fetch_binance_data(symbol: str, timeframe: str = '1d', limit: int = 500, save_dir: str = 'data/raw', proxy: str = None):
    """
    使用 CCXT 从币安 (Binance) 拉取 OHLCV 数据并保存为 CSV 文件。
    
    Args:
        symbol (str): 交易对名称, 例如 'BTC/USDT'
        timeframe (str): K线时间周期, 例如 '1d', '4h'
        limit (int): 拉取的K线数量
        save_dir (str): 原始数据保存目录
        proxy (str): 代理地址, 例如 'http://127.0.0.1:7890'
        
    Returns:
        str: 保存的文件路径，如果失败则返回 None
    """
    print(f"🚀 Fetching {symbol} {timeframe} data from Binance...")
    
    try:
        # Construct filename
        # 格式: 名称-K线时间周期-拉去日期-多少天 (例如 BTC-USDT-1d-251204-365)
        safe_symbol = symbol.replace('/', '-')
        current_date_str = datetime.now().strftime('%y%m%d')
        filename = f"{safe_symbol}-{timeframe}-{current_date_str}-{limit}.csv"
        file_path = os.path.join(save_dir, filename)

        # Check if file exists
        if os.path.exists(file_path):
            print(f"⚡ Data already exists: {file_path}")
            return file_path

        exchange_config = {
            'timeout': 30000,
            'enableRateLimit': True,
        }
        
        if proxy:
            exchange_config['proxies'] = {
                'http': proxy,
                'https': proxy,
            }
            print(f"🌐 Using proxy: {proxy}")

        exchange = ccxt.binance(exchange_config)
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        
        if not ohlcv:
            print("⚠️ No data fetched.")
            return None

        # Convert to DataFrame
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')

        # Drop incomplete candle
        # 获取 K 线持续时间 (秒)
        duration_seconds = exchange.parse_timeframe(timeframe)
        last_candle_start = df['timestamp'].iloc[-1]
        last_candle_end = last_candle_start + pd.Timedelta(seconds=duration_seconds)
        
        # 使用 UTC 时间进行比较 (df['timestamp'] 是 UTC, datetime.utcnow() 也是 UTC)
        if last_candle_end > datetime.utcnow():
            print(f"⚠️ Dropping incomplete candle: {last_candle_start}")
            df = df.iloc[:-1]
        
        # Ensure raw directory exists
        os.makedirs(save_dir, exist_ok=True)
        
        # Construct filename
        # 格式: 名称-K线时间周期-拉去日期-多少天 (例如 BTC-USDT-1d-251204-365)
        safe_symbol = symbol.replace('/', '-')
        current_date_str = datetime.now().strftime('%y%m%d')
        filename = f"{safe_symbol}-{timeframe}-{current_date_str}-{limit}.csv"
        file_path = os.path.join(save_dir, filename)
        
        # Save to CSV
        df.to_csv(file_path, index=False)
        print(f"✅ Data saved to {file_path}")
        print(df.tail(3))
        
        return file_path
        
    except Exception as e:
        print(f"❌ Error fetching data: {e}")
        return None

if __name__ == "__main__":
    # Test fetch
    # 检测到本地端口 7890 开放，尝试使用该代理
    PROXY = 'http://127.0.0.1:7890' 
    
    fetch_binance_data('BTC/USDT', '1d', 365, proxy=PROXY)
    fetch_binance_data('ETH/USDT', '1d', 365, proxy=PROXY)
