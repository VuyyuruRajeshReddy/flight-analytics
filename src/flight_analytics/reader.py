"""Read flight JSON files and exclude dirty records."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterator, List

from flight_analytics.config import REQUIRED_FIELDS


@dataclass
class ProcessingStats:
    """Track file and record processing counts."""

    files_processed: int = 0
    total_records: int = 0
    dirty_records: int = 0
    clean_records: int = 0


def discover_files(input_dir: Path) -> List[Path]:
    """Find all JSON files within the input directory."""
    input_dir = Path(input_dir)

    if not input_dir.is_dir():
        raise NotADirectoryError(
            f"Input directory does not exist or is not a directory: {input_dir}"
        )

    files = sorted(path for path in input_dir.rglob("*.json") if path.is_file())

    if not files:
        raise FileNotFoundError(f"No JSON files found in: {input_dir}")

    return files


def is_dirty_record(record: Any) -> bool:
    """Identify records with missing or null required fields."""
    if not isinstance(record, dict):
        return True

    return any(record.get(field) is None for field in REQUIRED_FIELDS)


def read_clean_records(
    input_dir: Path,
    stats: ProcessingStats,
) -> Iterator[Dict[str, Any]]:
    """Read JSON files and yield records without missing values."""
    for file_path in discover_files(input_dir):
        try:
            with file_path.open("r", encoding="utf-8") as file:
                records = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON file: {file_path}") from exc

        if not isinstance(records, list):
            raise ValueError(f"Expected a JSON array in: {file_path}")

        stats.files_processed += 1

        for record in records:
            stats.total_records += 1

            if is_dirty_record(record):
                stats.dirty_records += 1
                continue

            stats.clean_records += 1
            yield record
