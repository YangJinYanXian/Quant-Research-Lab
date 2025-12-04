import pandas as pd
import numpy as np

class FactorBacktest:
    """
    通用因子回测分析类 (General Factor Backtest Analysis Class)
    """
    def __init__(self, price_df, factor_name="Factor", periods=1):
        """
        初始化回测
        
        Args:
            price_df (pd.DataFrame): 价格数据 (Close Price), index=timestamp, columns=assets
            factor_name (str): 因子名称
            periods (int): 前瞻收益率周期 (Default: 1)
        """
        self.price_df = price_df
        self.factor_name = factor_name
        self.periods = periods
        self.factor_df = None
        self.forward_returns = None
        
    def calculate_factor(self, factor_func, **kwargs):
        """
        计算因子值
        
        Args:
            factor_func (callable): 因子计算函数, 接收 price_df 返回 factor_df
            **kwargs: 传递给 factor_func 的其他参数
        """
        print(f"🧮 Calculating {self.factor_name}...")
        try:
            self.factor_df = factor_func(self.price_df, **kwargs)
            print("✅ Calculation successful.")
        except Exception as e:
            print(f"❌ Error calculating factor: {e}")
            raise
            
    def prepare_data(self):
        """准备数据：计算前瞻收益率并对齐数据"""
        # Calculate Forward Returns (T+1)
        # Returns at time T are (Price(T+1) / Price(T)) - 1
        returns = self.price_df.pct_change(fill_method=None)
        self.forward_returns = returns.shift(-self.periods)
        
        # Align Factor and Forward Returns (drop NaNs)
        if self.factor_df is None:
            raise ValueError("Factor not calculated yet.")
            
        mask = (~self.factor_df.isna()) & (~self.forward_returns.isna())
        self.valid_factor = self.factor_df[mask]
        self.valid_returns = self.forward_returns[mask]
        
        n_rows = len(self.valid_factor)
        print(f"ℹ️ Valid samples for backtest: {n_rows} timeframes")
        
    def calculate_ic(self):
        """
        计算 IC (Information Coefficient)
        Rank Correlation between Factor and Forward Returns.
        """
        # Cross-sectional Rank IC (Spearman)
        ic_series = self.valid_factor.corrwith(self.valid_returns, axis=1, method='spearman')
        
        ic_mean = ic_series.mean()
        ic_std = ic_series.std()
        icir = ic_mean / ic_std if ic_std != 0 else 0
        
        return {
            'IC Mean': ic_mean,
            'IC Std': ic_std,
            'ICIR': icir,
            'IC > 0': (ic_series > 0).mean() # Win Rate of IC
        }
        
    def calculate_long_short_performance(self):
        """
        计算多空策略表现 (Long-Short Performance)
        权重构建: Dollar Neutral (Sum=0), Leverage=1 (Sum Abs=1 or 2).
        这里使用归一化权重: Sum(weights) = 0.
        """
        # Demean factor to ensure neutrality (去除市场beta影响)
        factor_demeaned = self.valid_factor.sub(self.valid_factor.mean(axis=1), axis=0)
        
        # Weights: proportional to factor strength
        abs_sum = factor_demeaned.abs().sum(axis=1)
        # Avoid division by zero
        weights = factor_demeaned.div(abs_sum, axis=0).fillna(0)
        
        # Portfolio Returns
        port_ret = (weights * self.valid_returns).sum(axis=1)
        
        # Performance Metrics (Assuming Daily 365 days for Crypto)
        annual_factor = 365
        
        total_ret = port_ret.mean() * annual_factor
        volatility = port_ret.std() * np.sqrt(annual_factor)
        sharpe = total_ret / volatility if volatility != 0 else 0
        
        # Max Drawdown
        cum_ret = (1 + port_ret).cumprod()
        running_max = cum_ret.cummax()
        drawdown = (cum_ret / running_max) - 1
        max_dd = drawdown.min()
        
        return {
            'Annualized Return': total_ret,
            'Annualized Volatility': volatility,
            'Sharpe Ratio': sharpe,
            'Max Drawdown': max_dd
        }, port_ret
        
    def run_report(self, output_path=None):
        """
        运行完整分析并打印报告
        
        Args:
            output_path (str): 报告保存路径 (支持 .md)
        """
        self.prepare_data()
        
        # 1. Calculations
        ic_metrics = self.calculate_ic()
        perf_metrics, port_ret = self.calculate_long_short_performance()
        stats = self.factor_df.describe().iloc[[1, 3, 7]]
        
        # 2. Console Output
        print("\n" + "="*50)
        print(f"📊 {self.factor_name} Performance Report")
        print("="*50)
        
        print("\n🔹 IC Analysis (Information Coefficient):")
        print(f"   Rank IC Mean:      {ic_metrics['IC Mean']:.4f}")
        print(f"   ICIR:              {ic_metrics['ICIR']:.4f}")
        print(f"   IC Win Rate:       {ic_metrics['IC > 0']:.2%}")
        
        print("\n🔹 Long-Short Strategy Performance:")
        print(f"   Annualized Return: {perf_metrics['Annualized Return']:.2%}")
        print(f"   Annual Volatility: {perf_metrics['Annualized Volatility']:.2%}")
        print(f"   Sharpe Ratio:      {perf_metrics['Sharpe Ratio']:.4f}")
        print(f"   Max Drawdown:      {perf_metrics['Max Drawdown']:.2%}")
        
        print("\n🔹 Factor Statistics:")
        print(stats)
        
        print("="*50)
        
        # 3. Save to File (Markdown support)
        if output_path:
            try:
                import os
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                
                md_content = f"""# {self.factor_name} Performance Report

## IC Analysis
- **Rank IC Mean**: {ic_metrics['IC Mean']:.4f}
- **ICIR**: {ic_metrics['ICIR']:.4f}
- **IC Win Rate**: {ic_metrics['IC > 0']:.2%}

## Long-Short Strategy Performance
- **Annualized Return**: {perf_metrics['Annualized Return']:.2%}
- **Annual Volatility**: {perf_metrics['Annualized Volatility']:.2%}
- **Sharpe Ratio**: {perf_metrics['Sharpe Ratio']:.4f}
- **Max Drawdown**: {perf_metrics['Max Drawdown']:.2%}

## Factor Statistics
```text
{stats}
```
"""
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(md_content)
                print(f"\n📝 Report saved to: {output_path}")
            except Exception as e:
                print(f"❌ Error saving report: {e}")
                
        return perf_metrics
