import argparse
from dataclasses import asdict
from pathlib import Path

from backtest import run_backtest
from config import StrategyConfig
from data_fetcher import fetch_and_save
from data_loader import load_price_data
from indicators_signals import generate_dual_ma_signals

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


def parse_args(defaults: StrategyConfig) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="双均线策略 vs 长期持有收益率对比")
    parser.add_argument("--symbol", type=str, default=defaults.symbol, help="股票/ETF 代码")
    parser.add_argument("--start", dest="start_date", type=str, default=defaults.start_date, help="开始日期 YYYY-MM-DD")
    parser.add_argument("--end", dest="end_date", type=str, default=defaults.end_date, help="结束日期 YYYY-MM-DD")
    parser.add_argument("--csv", dest="csv_path", type=str, default=None, help="指定 CSV 路径（默认按标的与日期自动匹配）")
    parser.add_argument("--price-col", type=str, default=defaults.price_col, help="价格列名")
    parser.add_argument("--short", dest="short_window", type=int, default=defaults.short_window, help="短期均线窗口")
    parser.add_argument("--long", dest="long_window", type=int, default=defaults.long_window, help="长期均线窗口")
    parser.add_argument("--ma-type", type=str, choices=["sma", "ema"], default=defaults.ma_type, help="均线类型")
    parser.add_argument("--fee", dest="fee_rate", type=float, default=defaults.fee_rate, help="单边换仓费率")
    parser.add_argument(
        "--no-auto-fetch",
        action="store_true",
        help="本地 CSV 不存在时不自动下载，直接报错",
    )
    return parser.parse_args()


def resolve_csv_path(cfg: StrategyConfig, custom_csv: str | None) -> Path:
    if custom_csv:
        return Path(custom_csv)
    start_tag = cfg.start_date.replace("-", "")
    end_tag = cfg.end_date.replace("-", "")
    return DATA_DIR / f"{cfg.symbol}_{start_tag}_{end_tag}.csv"


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    defaults = StrategyConfig()
    args = parse_args(defaults)

    cfg_dict = asdict(defaults)
    for key, val in vars(args).items():
        if key in cfg_dict and val is not None:
            cfg_dict[key] = val
    cfg = StrategyConfig(**cfg_dict)

    csv_path = resolve_csv_path(cfg, args.csv_path)
    if not csv_path.exists() and not args.no_auto_fetch:
        print(f"未找到本地文件 {csv_path}，正在自动下载...")
        csv_path = fetch_and_save(
            symbol=cfg.symbol,
            start_date=cfg.start_date,
            end_date=cfg.end_date,
        )

    df = load_price_data(
        csv_path=csv_path,
        price_col=cfg.price_col,
        start_date=cfg.start_date,
        end_date=cfg.end_date,
    )
    df_sig = generate_dual_ma_signals(
        df=df,
        short_window=cfg.short_window,
        long_window=cfg.long_window,
        ma_type=cfg.ma_type,
        allow_short=cfg.allow_short,
    )
    bt, metrics = run_backtest(
        df_sig,
        fee_rate=cfg.fee_rate,
    )

    actual_start = df.index[0].strftime("%Y-%m-%d")
    actual_end = df.index[-1].strftime("%Y-%m-%d")

    print(
        f"标的: {cfg.symbol} | 区间: {actual_start} ~ {actual_end} | "
        f"均线: ({cfg.short_window}, {cfg.long_window}) {cfg.ma_type.upper()}"
    )
    print(f"双均线收益率:   {metrics['strategy_return']:+.2%} (净值 {metrics['strategy_nav']:.4f})")
    print(f"长期持有收益率: {metrics['hold_return']:+.2%} (净值 {metrics['hold_nav']:.4f})")
    print(f"超额收益:       {metrics['excess_return']:+.2%}")

    output_csv = DATA_DIR / "backtest_result.csv"
    bt.to_csv(output_csv)


if __name__ == "__main__":
    main()