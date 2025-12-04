import pandas as pd
import numpy as np

def stddev(series: pd.Series, window: int) -> pd.Series:
    """
    计算滚动标准差。

    Args:
        series (pd.Series): 输入数据序列
        window (int): 滚动窗口大小

    Returns:
        pd.Series: 滚动标准差序列
        
    Formula:
        std(series, window)
    """
    return series.rolling(window=window).std()

def ts_argmax(series: pd.Series, window: int) -> pd.Series:
    """
    计算滚动窗口内最大值所在的位置（距离当前的周期数）。

    Args:
        series (pd.Series): 输入数据序列
        window (int): 滚动窗口大小

    Returns:
        pd.Series: 最大值位置索引
        
    Formula:
        argmax(series, window)
    """
    return series.rolling(window=window).apply(lambda x: x.argmax(), raw=True)

def rank(df: pd.DataFrame) -> pd.DataFrame:
    """
    计算横截面排名（归一化到 0-1 之间）。
    注意：如果只有一个标的，rank 结果将是固定值（通常是0.5或0）。

    Args:
        df (pd.DataFrame): 输入数据框 (通常是多标的宽表)

    Returns:
        pd.DataFrame: 排名结果 - 0.5
        
    Formula:
        rank_pct(x) - 0.5
    """
    return df.rank(axis=1, pct=True) - 0.5

def signed_power(series: pd.Series, power: float) -> pd.Series:
    """
    保持符号的幂运算。

    Args:
        series (pd.Series): 输入数据序列
        power (float): 幂指数

    Returns:
        pd.Series: Sign(x) * |x|^power
        
    Formula:
        sign(x) * |x|^power
    """
    return np.sign(series) * (np.abs(series) ** power)

def returns(close: pd.Series) -> pd.Series:
    """
    计算简单收益率。

    Args:
        close (pd.Series): 收盘价序列

    Returns:
        pd.Series: (当前收盘价 / 上期收盘价) - 1
        
    Formula:
        close_t / close_{t-1} - 1
    """
    return close / close.shift(1) - 1
