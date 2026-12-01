
from pathlib import Path

from incident_intelligence.ingestion.loader import load_jsonl
from incident_intelligence.storage.parquet import write_parquet


INPUT_PATH = Path("data/sample/application_logs.jsonl")
OUTPUT_PATH = Path("data/parquet/application_logs.parquet")


def main():
    dataframe, rejected = load_jsonl(INPUT_PATH)

    print(f"Valid records: {dataframe.height:,}")
    print(f"Rejected records: {len(rejected):,}")

    if rejected:
        print("First rejected record:")
        print(rejected[0])

    output = write_parquet(
        dataframe,
        OUTPUT_PATH,
    )

    print(f"Parquet written to: {output}")
    print(f"File size: {output.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
