from factors.library.operators import rank, ts_argmax, signed_power, stddev, returns
import pandas as pd
import numpy as np

def alpha_001(close: pd.DataFrame) -> pd.DataFrame:
    """
    Alpha#1

    Purpose (用途):
        计算 WorldQuant Alpha #1 因子值。
    
    Formula (公式):
        rank(Ts_ArgMax(SignedPower(((returns < 0) ? stddev(returns, 20) : close), 2.), 5)) - 0.5

    Data Needed (所需数据):
        - 周期: 日线 (Daily) 或其他低频周期
        - 字段: 收盘价 (Close Price)
    
    Scope (适用范围):
        - 最小标的数量 (Minimum Assets): > 1 (因涉及 rank 横截面排名，单个标的无法计算有效值)

    Factor Meaning (因子意义):
        - 市场特征: 混合型动量/反转因子 (Hybrid Momentum/Reversal)。
        - 物理/抽象意义: 
            该因子捕捉了极端事件（价格高点或波动率高点）发生的时效性。
            当收益率为正时，关注过去5天内最高收盘价发生的时间；当收益率为负时，关注过去5天内最高波动率发生的时间。
            Rank 值越高，表示该极端事件发生得越近（越新鲜）。
            - 在上涨行情中（Returns >= 0），追逐近期创出新高的资产（动量效应）。
            - 在下跌行情中（Returns < 0），买入近期波动率爆发的资产（可能是恐慌抛售后的反转机会）。
            本质上，它是一种根据市场状态（涨/跌）动态调整关注点（价格/风险）的择时策略。

    Args:
        close (pd.DataFrame): 收盘价数据 (宽表: index=time, columns=assets)

    Returns:
        pd.DataFrame: 因子值 (Cross-sectional rank, centered at 0)
    """
    # 1. 计算收益率
    # returns = close / close.shift(1) - 1
    ret = returns(close)
    
    # 2. 计算条件部分: (returns < 0) ? stddev(returns, 20) : close
    # 如果 returns < 0, 取 stddev(returns, 20), 否则取 close
    # 注意: stddev 需要 20 周期滚动
    ret_std = stddev(ret, 20)
    
    # 使用 DataFrame.where: cond 为 False 的地方会被替换为 other
    # 我们想要: cond(True) -> ret_std, cond(False) -> close
    # df.where(cond, other) 保留 cond 为 True 的值, 替换 False 的值
    # 所以: ret_std.where(ret < 0, close)
    # 这里的逻辑是: 
    #   当 ret < 0 (True): 保持 ret_std
    #   当 ret >= 0 (False): 替换为 close
    inner = ret_std.where(ret < 0, close)
    
    # 3. SignedPower(..., 2.)
    sp = signed_power(inner, 2.0)
    
    # 4. Ts_ArgMax(..., 5)
    tmax = ts_argmax(sp, 5)
    
    # 5. rank(...) - 0.5
    # operators.rank 已经包含了 -0.5 的操作
    # Formula in operators.rank: rank_pct(x) - 0.5
    return rank(tmax)
