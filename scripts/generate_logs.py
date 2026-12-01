
import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import UUID


SERVICES = [
    "api-gateway",
    "order-service",
    "payment-service",
    "inventory-service",
    "postgres-db",
]

HTTP_METHODS = ["GET", "POST", "PUT", "DELETE"]

ENDPOINTS = [
    "/api/orders",
    "/api/orders/{id}",
    "/api/payments",
    "/api/inventory",
    "/api/health",
]

START_TIME = datetime(
    2026, 12, 1, 10, 0, 0,
    tzinfo=timezone.utc,
)

DURATION_MINUTES = 60


def generate_uuid(rng: random.Random) -> str:
    """Generate a deterministic UUID using the supplied RNG."""
    return str(UUID(int=rng.getrandbits(128)))


def choose_status(
    rng: random.Random,
    weights: list[tuple[int, float]],
) -> int:
    statuses, probabilities = zip(*weights)
    return rng.choices(
        statuses,
        weights=probabilities,
        k=1,
    )[0]


def classify_level(status_code: int | None, duration_ms: int) -> str:
    if status_code is not None and status_code >= 500:
        return "ERROR"

    if status_code is not None and status_code >= 400:
        return "WARNING"

    if duration_ms >= 1000:
        return "WARNING"

    return "INFO"


def generate_event(
    rng: random.Random,
    timestamp: datetime,
    correlation_id: str,
) -> dict:
    service = rng.choices(
        SERVICES,
        weights=[35, 25, 15, 15, 10],
        k=1,
    )[0]

    method = rng.choice(HTTP_METHODS)
    endpoint = rng.choice(ENDPOINTS)

    minute = int(
        (timestamp - START_TIME).total_seconds() // 60
    )

    status_code = 200
    duration_ms = rng.randint(10, 250)
    message = "Request completed successfully"

    # Incident 1: Database degradation (minute 15-25)
    if 15 <= minute <= 25:

        if service == "postgres-db":
            duration_ms = rng.randint(800, 4000)
            status_code = None
            message = "Database query latency exceeded threshold"

        elif service in ["order-service", "api-gateway"]:
            status_code = choose_status(
                rng,
                [(200, 45), (500, 35), (503, 20)],
            )
            duration_ms = rng.randint(1200, 5000)
            message = "Database dependency timeout"

    # Incident 2: Payment cascading failure (minute 33-42)
    elif 33 <= minute <= 42:

        if service == "payment-service":
            status_code = choose_status(
                rng,
                [(200, 15), (500, 45), (503, 40)],
            )
            duration_ms = rng.randint(1000, 5000)
            message = "Payment provider connection failure"

        elif service in ["order-service", "api-gateway"]:
            status_code = choose_status(
                rng,
                [(200, 55), (500, 25), (503, 20)],
            )
            duration_ms = rng.randint(500, 3500)
            message = "Upstream payment service unavailable"

    # Incident 3: Traffic anomaly (minute 48-55)
    elif 48 <= minute <= 55:

        if service in ["api-gateway", "order-service"]:
            status_code = choose_status(
                rng,
                [(200, 65), (429, 15), (500, 10), (503, 10)],
            )
            duration_ms = rng.randint(500, 3000)
            message = "High traffic detected"

        else:
            duration_ms = rng.randint(100, 1500)

    else:
        # Normal operating conditions
        status_code = choose_status(
            rng,
            [(200, 96), (400, 2), (404, 1), (401, 1)],
        )

        duration_ms = rng.randint(10, 300)

        if status_code == 200:
            message = "Request completed successfully"
        else:
            message = "Client request error"

    return {
        "timestamp": timestamp.isoformat(),
        "level": classify_level(status_code, duration_ms),
        "service": service,
        "environment": "production",
        "host": f"{service}-{rng.randint(1, 3)}",
        "method": method,
        "endpoint": endpoint,
        "status_code": status_code,
        "duration_ms": duration_ms,
        "message": message,
        "request_id": generate_uuid(rng),
        "correlation_id": correlation_id,
    }


def generate_logs(
    total_events: int,
    seed: int,
) -> list[dict]:

    rng = random.Random(seed)

    events = []

    # Most events are distributed across the full hour.
    baseline_count = int(total_events * 0.85)

    offsets = [
        rng.uniform(0, DURATION_MINUTES * 60)
        for _ in range(baseline_count)
    ]

    # Concentrate additional traffic during the traffic anomaly.
    traffic_count = total_events - baseline_count

    offsets.extend(
        rng.uniform(48 * 60, 55 * 60)
        for _ in range(traffic_count)
    )

    rng.shuffle(offsets)

    # Reuse correlation IDs to simulate distributed requests.
    correlation_ids = [
        generate_uuid(rng)
        for _ in range(max(1, total_events // 3))
    ]

    for offset in offsets:
        timestamp = START_TIME + timedelta(seconds=offset)

        correlation_id = rng.choice(correlation_ids)

        event = generate_event(
            rng=rng,
            timestamp=timestamp,
            correlation_id=correlation_id,
        )

        events.append(event)

    events.sort(key=lambda event: event["timestamp"])

    return events


def save_jsonl(events: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open("w", encoding="utf-8") as file:
        for event in events:
            file.write(
                json.dumps(event, ensure_ascii=False) + "\n"
            )


def main():
    parser = argparse.ArgumentParser(
        description="Generate synthetic application logs"
    )

    parser.add_argument(
        "--events",
        type=int,
        default=20_000,
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/sample/application_logs.jsonl"),
    )

    args = parser.parse_args()

    if args.events <= 0:
        parser.error("--events must be greater than zero")

    events = generate_logs(
        total_events=args.events,
        seed=args.seed,
    )

    save_jsonl(
        events=events,
        output_path=args.output,
    )

    print(f"Generated {len(events):,} events")
    print(f"Output: {args.output}")
    print(f"Seed: {args.seed}")


if __name__ == "__main__":
    main()
