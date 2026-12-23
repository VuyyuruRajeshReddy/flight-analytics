import json
import random
from datetime import date

import pytest

from flight_analytics.config import REQUIRED_FIELDS
from flight_analytics.generator import generate_flights, inject_nulls


def test_generate_flights(tmp_path):
    output = tmp_path / "flights"

    result = generate_flights(
        output_dir=output,
        num_files=105,
        num_cities=100,
        seed=42,
    )

    files = list(output.rglob("*.json"))
    cities = (output / "cities.txt").read_text(encoding="utf-8").splitlines()

    assert len(files) == 105
    assert len(cities) == 100
    assert len(set(cities)) == 100
    assert len(list(output.glob("batch_*"))) == 2

    total = 0
    dirty = 0
    today = date.today()

    for path in files:
        records = json.loads(path.read_text(encoding="utf-8"))

        assert 50 <= len(records) <= 100
        assert path.name.startswith(today.strftime("%m-%y"))
        assert path.name.endswith("-flights.json")

        for record in records:
            total += 1

            assert set(record) == set(REQUIRED_FIELDS)

            if any(value is None for value in record.values()):
                dirty += 1
                continue

            flight_date = date.fromisoformat(record["date"])

            assert flight_date.year == today.year
            assert flight_date.month == today.month
            assert record["origin_city"] in cities
            assert record["destination_city"] in cities
            assert record["origin_city"] != record["destination_city"]

            expected_name = (
                f"{today.strftime('%m-%y')}-{record['origin_city']}-flights.json"
            )

            assert path.name == expected_name
            assert 1800 <= record["flight_duration_secs"] <= 64800
            assert 1 <= record["#_of_passengers_on_board"] <= 350

    assert result["files_created"] == len(files)
    assert result["total_records"] == total
    assert result["dirty_records"] == dirty
    assert 0 < dirty < total


def test_null_injection():
    record = dict.fromkeys(REQUIRED_FIELDS, "value")

    inject_nulls(record, random.Random(42))

    assert any(value is None for value in record.values())
    assert set(record) == set(REQUIRED_FIELDS)


@pytest.mark.parametrize("count", [0, -1])
def test_invalid_file_count(tmp_path, count):
    with pytest.raises(ValueError):
        generate_flights(tmp_path, num_files=count)


@pytest.mark.parametrize("rate", [0, 0.004, 0.011, 1])
def test_invalid_dirty_rate(tmp_path, rate):
    with pytest.raises(ValueError):
        generate_flights(tmp_path, dirty_rate=rate)


@pytest.mark.parametrize("rate", [0.005, 0.01])
def test_valid_dirty_rate_boundaries(tmp_path, rate):
    result = generate_flights(
        tmp_path,
        num_files=1,
        dirty_rate=rate,
    )

    assert result["files_created"] == 1


def test_existing_output_protection(tmp_path):
    existing = tmp_path / "existing.txt"
    existing.write_text("keep this", encoding="utf-8")

    with pytest.raises(FileExistsError):
        generate_flights(tmp_path, num_files=1)

    assert existing.read_text(encoding="utf-8") == "keep this"


def test_reproducible_generation(tmp_path):
    first = tmp_path / "first"
    second = tmp_path / "second"

    generate_flights(first, num_files=3, seed=42)
    generate_flights(second, num_files=3, seed=42)

    first_files = {
        path.relative_to(first): path.read_bytes() for path in first.rglob("*.json")
    }

    second_files = {
        path.relative_to(second): path.read_bytes() for path in second.rglob("*.json")
    }

    assert first_files == second_files
