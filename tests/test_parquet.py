
from pathlib import Path

from incident_intelligence.ingestion.loader import load_jsonl
from incident_intelligence.storage.parquet import (
    read_parquet,
    write_parquet,
)


def test_parquet_roundtrip(tmp_path):
    source = Path("data/sample/application_logs.jsonl")

    dataframe, rejected = load_jsonl(source)

    assert len(rejected) == 0

    output = tmp_path / "test_logs.parquet"

    write_parquet(dataframe, output)

    restored = read_parquet(output)

    assert restored.height == dataframe.height
    assert restored.columns == dataframe.columns

    assert restored["timestamp"].dtype == dataframe["timestamp"].dtype

    assert restored.equals(dataframe)
