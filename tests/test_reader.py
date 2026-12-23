import json

import pytest

from flight_analytics.config import REQUIRED_FIELDS
from flight_analytics.reader import (
    ProcessingStats,
    discover_files,
    is_dirty_record,
    read_clean_records,
)


@pytest.fixture
def valid_record():
    return {
        "date": "2026-12-01",
        "origin_city": "Boston",
        "destination_city": "Chicago",
        "flight_duration_secs": 7200,
        "#_of_passengers_on_board": 150,
    }


def test_clean_record(valid_record):
    assert not is_dirty_record(valid_record)


@pytest.mark.parametrize("field", REQUIRED_FIELDS)
def test_null_fields(valid_record, field):
    valid_record[field] = None

    assert is_dirty_record(valid_record)


@pytest.mark.parametrize("field", REQUIRED_FIELDS)
def test_missing_fields(valid_record, field):
    del valid_record[field]

    assert is_dirty_record(valid_record)


@pytest.mark.parametrize("record", [None, {}, [], "invalid"])
def test_invalid_records(record):
    assert is_dirty_record(record)


def test_recursive_reading_and_cleaning(tmp_path, valid_record):
    batch = tmp_path / "batch_0001"
    batch.mkdir()

    dirty = valid_record.copy()
    dirty["origin_city"] = None
    dirty["destination_city"] = None

    missing = valid_record.copy()
    del missing["date"]

    (batch / "first.json").write_text(
        json.dumps([valid_record, dirty]),
        encoding="utf-8",
    )

    (tmp_path / "second.json").write_text(
        json.dumps([missing, valid_record]),
        encoding="utf-8",
    )

    (tmp_path / "cities.txt").write_text(
        "Boston\nChicago\n",
        encoding="utf-8",
    )

    stats = ProcessingStats()
    clean = list(read_clean_records(tmp_path, stats))

    assert len(discover_files(tmp_path)) == 2
    assert len(clean) == 2
    assert stats.files_processed == 2
    assert stats.total_records == 4
    assert stats.dirty_records == 2
    assert stats.clean_records == 2


def test_missing_directory(tmp_path):
    with pytest.raises(NotADirectoryError):
        discover_files(tmp_path / "missing")


def test_empty_directory(tmp_path):
    with pytest.raises(FileNotFoundError):
        discover_files(tmp_path)


def test_invalid_json(tmp_path):
    (tmp_path / "invalid.json").write_text(
        "{invalid",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Invalid JSON"):
        list(read_clean_records(tmp_path, ProcessingStats()))


def test_invalid_json_structure(tmp_path):
    (tmp_path / "invalid.json").write_text(
        "{}",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Expected a JSON array"):
        list(read_clean_records(tmp_path, ProcessingStats()))
