import pandas as pd
import sys
import os
import glob
import warnings

# Filter warnings
warnings.filterwarnings('ignore')

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backtest.engine import FactorBacktest
from factors.alpha101.alpha_001 import alpha_001

def get_latest_processed_file():
    processed_dir = os.path.join('data', 'processed')
    pattern = os.path.join(processed_dir, 'alpha_001-*.csv')
    files = glob.glob(pattern)
    if not files:
        return None
    return max(files, key=os.path.getctime)

def test_run():
    print("🚀 Starting Alpha 001 Backtest...")
    
    # 1. Load Data
    data_file = get_latest_processed_file()
    if not data_file:
        print("❌ No processed data found. Please run data processor.")
        return
        
    print(f"📂 Loading data from: {os.path.basename(data_file)}")
    df = pd.read_csv(data_file, index_col='timestamp', parse_dates=True)
    
    # 2. Initialize Backtest
    backtest = FactorBacktest(df, factor_name="Alpha 001")
    
    # 3. Calculate Factor
    backtest.calculate_factor(alpha_001)
    
    # 4. Run Analysis
    report_dir = os.path.join('data', 'reports')
    # Filename: report_alpha_001-BTC-ETH-....md
    report_path = os.path.join(report_dir, f"report_{os.path.basename(data_file).replace('.csv', '.md')}")
    backtest.run_report(output_path=report_path)
    
    # 5. Save Factor Values
    save_dir = os.path.join('data', 'factors')
    os.makedirs(save_dir, exist_ok=True)
    output_path = os.path.join(save_dir, f"factor_values_{os.path.basename(data_file)}")
    backtest.factor_df.to_csv(output_path)
    print(f"\n💾 Factor values saved to: {output_path}")

if __name__ == "__main__":
    test_run()
