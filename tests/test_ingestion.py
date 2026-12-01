
from pathlib import Path

from incident_intelligence.ingestion.loader import load_jsonl


def test_load_generated_logs():
    path = Path("data/sample/application_logs.jsonl")

    dataframe, rejected = load_jsonl(path)

    assert dataframe.height == 20_000
    assert len(rejected) == 0

    assert "timestamp" in dataframe.columns
    assert "correlation_id" in dataframe.columns
    assert "request_id" in dataframe.columns

    assert dataframe["timestamp"].dtype.time_zone == "UTC"
