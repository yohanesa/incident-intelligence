
from pathlib import Path

import polars as pl


def write_parquet(
    dataframe: pl.DataFrame,
    path: str | Path,
) -> Path:
    path = Path(path)

    if dataframe.is_empty():
        raise ValueError("Cannot write an empty DataFrame")

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    dataframe.write_parquet(
        path,
        compression="zstd",
        statistics=True,
    )

    return path


def read_parquet(
    path: str | Path,
) -> pl.DataFrame:
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(path)

    return pl.read_parquet(path)
