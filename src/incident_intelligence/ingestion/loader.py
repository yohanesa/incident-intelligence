
import json
from pathlib import Path

import polars as pl
from pydantic import ValidationError

from incident_intelligence.models import LogEvent


def load_jsonl(path: str | Path) -> tuple[pl.DataFrame, list[dict]]:
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(path)

    valid_records = []
    rejected_records = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                event = LogEvent.model_validate_json(line)

                record = event.model_dump(mode="json")
                valid_records.append(record)

            except (ValidationError, ValueError, json.JSONDecodeError) as exc:
                rejected_records.append({
                    "line_number": line_number,
                    "raw": line.strip(),
                    "error": str(exc),
                })

    if valid_records:
        dataframe = pl.from_dicts(valid_records)

        dataframe = dataframe.with_columns(
            pl.col("timestamp").str.to_datetime(
                time_zone="UTC"
            )
        )
    else:
        dataframe = pl.DataFrame()

    return dataframe, rejected_records
