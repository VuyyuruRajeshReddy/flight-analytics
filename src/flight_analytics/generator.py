"""Generate synthetic flight records and write them to JSON files."""

import calendar
import json
import random
from datetime import date
from pathlib import Path
from typing import Any, Dict, List

from flight_analytics.cities import select_cities
from flight_analytics.config import (
    DEFAULT_OUTPUT_DIR,
    DIRTY_RATE,
    MAX_DIRTY_RATE,
    MAX_DURATION_SECS,
    MAX_PASSENGERS,
    MAX_RECORDS,
    MIN_DIRTY_RATE,
    MIN_DURATION_SECS,
    MIN_PASSENGERS,
    MIN_RECORDS,
    NUM_CITIES,
    NUM_FILES,
    RANDOM_SEED,
    REQUIRED_FIELDS,
)


def generate_record(
    origin: str,
    destinations: List[str],
    year: int,
    month: int,
    rng: random.Random,
) -> Dict[str, Any]:
    """Generate a flight record for the given origin city."""
    last_day = calendar.monthrange(year, month)[1]
    flight_date = date(year, month, rng.randint(1, last_day))

    return {
        "date": flight_date.isoformat(),
        "origin_city": origin,
        "destination_city": rng.choice(destinations),
        "flight_duration_secs": rng.randint(MIN_DURATION_SECS, MAX_DURATION_SECS),
        "#_of_passengers_on_board": rng.randint(MIN_PASSENGERS, MAX_PASSENGERS),
    }


def inject_nulls(
    record: Dict[str, Any],
    rng: random.Random,
) -> None:
    """Replace one or more randomly selected fields with null values."""
    field_count = rng.randint(1, len(REQUIRED_FIELDS))

    for field in rng.sample(REQUIRED_FIELDS, field_count):
        record[field] = None


def generate_flights(
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    num_files: int = NUM_FILES,
    num_cities: int = NUM_CITIES,
    dirty_rate: float = DIRTY_RATE,
    seed: int = RANDOM_SEED,
) -> Dict[str, int]:
    """Generate flight JSON files and return generation counts."""
    if num_files <= 0:
        raise ValueError("Number of files must be positive.")

    if not MIN_DIRTY_RATE <= dirty_rate <= MAX_DIRTY_RATE:
        raise ValueError("Dirty rate must be between 0.005 and 0.01.")

    rng = random.Random(seed)
    cities = select_cities(num_cities, rng)

    output_dir = Path(output_dir)

    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Output directory is not empty: {output_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)

    (output_dir / "cities.txt").write_text(
        "\n".join(sorted(cities)) + "\n",
        encoding="utf-8",
    )

    today = date.today()
    month_year = today.strftime("%m-%y")

    destinations = {
        origin: [city for city in cities if city != origin] for origin in cities
    }

    total_records = 0
    dirty_records = 0
    files_created = 0

    while files_created < num_files:
        batch_number = files_created // num_cities + 1
        batch_dir = output_dir / f"batch_{batch_number:04d}"
        batch_dir.mkdir(exist_ok=True)

        origins = rng.sample(cities, len(cities))

        for origin in origins:
            if files_created >= num_files:
                break

            records = []
            record_count = rng.randint(MIN_RECORDS, MAX_RECORDS)

            for _ in range(record_count):
                record = generate_record(
                    origin,
                    destinations[origin],
                    today.year,
                    today.month,
                    rng,
                )

                if rng.random() < dirty_rate:
                    inject_nulls(record, rng)
                    dirty_records += 1

                records.append(record)

            file_path = batch_dir / (f"{month_year}-{origin}-flights.json")

            with file_path.open("w", encoding="utf-8") as file:
                json.dump(records, file, ensure_ascii=False)

            total_records += record_count
            files_created += 1

    return {
        "files_created": files_created,
        "total_records": total_records,
        "dirty_records": dirty_records,
    }
