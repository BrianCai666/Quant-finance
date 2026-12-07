from pathlib import Path

import pandas as pd


def load_price_data(
    csv_path: str | Path,
    price_col: str = "close",
    start_date: str | None = None,
    end_date: str | None = None,
) -> pd.DataFrame:
    df = pd.read_csv(Path(csv_path))
    df.columns = [col.strip().lower() for col in df.columns]

    date_col = "date" if "date" in df.columns else df.columns[0]
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = (
        df.dropna(subset=[date_col])
        .sort_values(date_col)
        .drop_duplicates(subset=[date_col])
        .set_index(date_col)
    )

    if start_date:
        df = df[df.index >= pd.to_datetime(start_date)]
    if end_date:
        df = df[df.index <= pd.to_datetime(end_date)]

    target_col = price_col.lower()
    if target_col not in df.columns:
        numeric_cols = df.select_dtypes(include="number").columns
        if len(numeric_cols) == 0:
            raise ValueError("CSV 中未找到可用的价格数值列")
        target_col = numeric_cols[0]

    df["price"] = pd.to_numeric(df[target_col], errors="coerce")
    df = df.dropna(subset=["price"])

    if df.empty:
        raise ValueError("筛选后的价格数据为空，请检查日期范围或 CSV 文件")

    return df[["price"]]