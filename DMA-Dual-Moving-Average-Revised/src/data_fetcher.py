import argparse
from pathlib import Path

import akshare as ak
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


def fetch_and_save(
    symbol: str = "QQQM",
    start_date: str = "2024-12-01",
    end_date: str = "2025-12-31",
) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    df = ak.stock_us_hist_sina(symbol=symbol)
    df["date"] = pd.to_datetime(df["date"])
    df_sub = df[
        (df["date"] >= pd.to_datetime(start_date))
        & (df["date"] <= pd.to_datetime(end_date))
    ]

    start_tag = start_date.replace("-", "")
    end_tag = end_date.replace("-", "")
    output_file = DATA_DIR / f"{symbol}_{start_tag}_{end_tag}.csv"
    df_sub.to_csv(output_file, index=False)
    print(f"保存成功，共 {len(df_sub)} 条记录 -> {output_file}")
    return output_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="下载美股/ETF 历史日线 CSV")
    parser.add_argument("--symbol", type=str, default="QQQM", help="标的代码，如 EWJV、QQQ")
    parser.add_argument("--start", dest="start_date", type=str, default="2024-12-01", help="开始日期 YYYY-MM-DD")
    parser.add_argument("--end", dest="end_date", type=str, default="2025-12-31", help="结束日期 YYYY-MM-DD")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    fetch_and_save(symbol=args.symbol, start_date=args.start_date, end_date=args.end_date)