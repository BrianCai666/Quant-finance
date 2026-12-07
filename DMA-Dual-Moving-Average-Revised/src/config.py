from dataclasses import dataclass


@dataclass
class StrategyConfig:
    symbol: str = "QQQM"
    start_date: str = "2024-12-01"
    end_date: str = "2025-12-31"
    price_col: str = "close"

    short_window: int = 20
    long_window: int = 100
    ma_type: str = "sma"
    allow_short: bool = False

    fee_rate: float = 0.0005
    trading_days: int = 252