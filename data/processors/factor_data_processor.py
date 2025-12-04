import pandas as pd
import os
import sys
from datetime import datetime

# Add project root to path to allow imports from data.fetchers
# Current file is in data/processors/, so root is ../../
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from data.fetchers.binance_fetcher import fetch_binance_data

def alpha_001(symbols: list = None, timeframe: str = '1d', limit: int = 365, keep_columns: list = None, proxy: str = None) -> str:
    """
    处理 Alpha 001 所需数据 (Wide Format: Index=Time, Columns=Assets).
    
    Args:
        symbols (list): 交易对列表, 默认为 ['BTC/USDT', 'ETH/USDT']
        timeframe (str): 周期
        limit (int): 数量
        keep_columns (list): 需要保留的列，默认为 ['timestamp', 'close']
        proxy (str): 代理
        
    Returns:
        str: 处理后的文件路径
    """
    if symbols is None:
        symbols = ['BTC/USDT', 'ETH/USDT']
    if keep_columns is None:
        keep_columns = ['timestamp', 'close']
        
    print(f"⚙️ Processing data for Alpha 001: {symbols} {timeframe}...")
    
    dfs = []
    # Identify the value column (e.g. 'close')
    value_cols = [col for col in keep_columns if col != 'timestamp']
    if len(value_cols) != 1:
        print("⚠️ Warning: Multiple value columns requested. Using the first one for wide format.")
    value_col = value_cols[0] if value_cols else 'close'

    for symbol in symbols:
        # 1. 获取数据 (会自动检查是否存在)
        raw_path = fetch_binance_data(symbol, timeframe, limit, proxy=proxy)
        if not raw_path:
            print(f"❌ Failed to get raw data for {symbol}.")
            continue
            
        # 2. 读取数据
        try:
            df = pd.read_csv(raw_path)
            # Ensure timestamp is datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Check columns
            if value_col not in df.columns:
                print(f"❌ Missing column {value_col} in {symbol}")
                continue
                
            # Extract and set index
            df_subset = df[['timestamp', value_col]].set_index('timestamp')
            # Rename column to symbol
            safe_symbol = symbol.replace('/', '-')
            df_subset.columns = [safe_symbol]
            
            dfs.append(df_subset)
            
        except Exception as e:
            print(f"❌ Error processing {symbol}: {e}")
            return None
    
    if not dfs:
        print("❌ No data processed.")
        return None
        
    # 3. 合并数据 (Wide Format)
    # axis=1 performs outer join on index (timestamp) by default
    df_wide = pd.concat(dfs, axis=1)
    df_wide.sort_index(inplace=True)
    
    # 4. 保存处理后的文件
    # 命名: alpha_001-{symbol_summary}-{date}.csv
    # Symbol summary: BTC-ETH (if few), or Multi (if many)
    safe_symbols = [s.replace('/', '').replace('USDT', '') for s in symbols]
    if len(safe_symbols) <= 3:
        symbol_str = "-".join(safe_symbols)
    else:
        symbol_str = f"Multi{len(symbols)}"
        
    current_date_str = datetime.now().strftime('%y%m%d')
    processed_filename = f"alpha_001-{symbol_str}-{timeframe}-{current_date_str}-{limit}.csv"
    
    save_dir = 'data/processed'
    os.makedirs(save_dir, exist_ok=True)
    processed_path = os.path.join(save_dir, processed_filename)
    
    # Save with index (timestamp)
    df_wide.to_csv(processed_path)
    print(f"✅ Processed data saved to {processed_path}")
    print(df_wide.tail())
    
    return processed_path

if __name__ == "__main__":
    # Test
    # Check for proxy env var or default
    PROXY = 'http://127.0.0.1:7890'
    alpha_001(symbols=['BTC/USDT', 'ETH/USDT'], timeframe='1d', limit=365, proxy=PROXY)
