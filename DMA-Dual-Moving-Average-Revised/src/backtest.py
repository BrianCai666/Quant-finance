import pandas as pd


def run_backtest(
    df: pd.DataFrame,
    fee_rate: float = 0.0,
) -> tuple[pd.DataFrame, dict]:
    bt = df.copy()

    # 每日涨跌幅
    bt["ret"] = bt["price"].pct_change().fillna(0.0)

    # 仓位变化时按单边费率扣除交易成本
    turnover = bt["trade_diff"].abs()
    bt["strategy_ret"] = bt["position"] * bt["ret"] - turnover * fee_rate

    # 累计净值（起始为 1.0）
    bt["hold_nav"] = (1.0 + bt["ret"]).cumprod()
    bt["strategy_nav"] = (1.0 + bt["strategy_ret"]).cumprod()

    strategy_nav = float(bt["strategy_nav"].iloc[-1])
    hold_nav = float(bt["hold_nav"].iloc[-1])
    strategy_return = strategy_nav - 1.0
    hold_return = hold_nav - 1.0

    metrics = {
        "strategy_nav": strategy_nav,
        "hold_nav": hold_nav,
        "strategy_return": strategy_return,
        "hold_return": hold_return,
        "excess_return": strategy_return - hold_return,
    }
    return bt, metrics