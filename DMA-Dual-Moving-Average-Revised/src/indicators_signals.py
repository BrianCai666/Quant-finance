import numpy as np
import pandas as pd


def generate_dual_ma_signals(
    df: pd.DataFrame,
    short_window: int = 20,
    long_window: int = 60,
    ma_type: str = "sma",
    allow_short: bool = False,
) -> pd.DataFrame:
    if short_window >= long_window:
        raise ValueError("short_window 应小于 long_window")

    out = df.copy()
    price = out["price"]

    if ma_type.lower() == "ema":
        out["ma_short"] = price.ewm(span=short_window, adjust=False).mean()
        out["ma_long"] = price.ewm(span=long_window, adjust=False).mean()
    else:
        out["ma_short"] = price.rolling(short_window).mean()
        out["ma_long"] = price.rolling(long_window).mean()

    if allow_short:
        out["signal"] = np.where(
            out["ma_short"] > out["ma_long"],
            1,
            np.where(out["ma_short"] < out["ma_long"], -1, 0),
        )
    else:
        out["signal"] = np.where(out["ma_short"] > out["ma_long"], 1, 0)

    # 昨日信号决定今日仓位，避免未来函数
    out["position"] = out["signal"].shift(1).fillna(0.0)
    out["trade_diff"] = out["position"].diff().fillna(0.0)
    return out