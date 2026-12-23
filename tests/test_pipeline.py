import json

import pytest

from flight_analytics.generator import generate_flights
from flight_analytics.pipeline import analyze_flights


def test_generated_dataset_analysis(tmp_path):
    generated = generate_flights(
        tmp_path,
        num_files=20,
        num_cities=100,
        seed=42,
    )

    result = analyze_flights(tmp_path)

    processing = result["processing"]
    balances = result["passenger_balances"]

    assert processing["files_processed"] == 20
    assert processing["total_records"] == generated["total_records"]
    assert processing["dirty_records"] == generated["dirty_records"]

    assert (
        processing["clean_records"] + processing["dirty_records"]
        == processing["total_records"]
    )

    assert len(result["top_destinations"]) == 25
    assert len(balances["cities"]) == 100
    assert balances["total_net_balance"] == 0

    assert (
        balances["total_arriving_passengers"] == balances["total_departing_passengers"]
    )

    assert result["analysis_runtime_ms"] >= 0

    json.dumps(result)


def test_city_with_no_passenger_movements(tmp_path):
    (tmp_path / "cities.txt").write_text(
        "Boston\nChicago\nZurich\n",
        encoding="utf-8",
    )

    records = [
        {
            "date": "2026-12-01",
            "origin_city": "Boston",
            "destination_city": "Chicago",
            "flight_duration_secs": 3600,
            "#_of_passengers_on_board": 100,
        }
    ]

    (tmp_path / "flights.json").write_text(
        json.dumps(records),
        encoding="utf-8",
    )

    result = analyze_flights(tmp_path)

    balances = {
        row["city"]: row["net_balance"]
        for row in result["passenger_balances"]["cities"]
    }

    assert balances == {
        "Boston": -100,
        "Chicago": 100,
        "Zurich": 0,
    }


def test_dirty_records_excluded_from_analytics(tmp_path):
    clean = {
        "date": "2026-12-01",
        "origin_city": "Boston",
        "destination_city": "Chicago",
        "flight_duration_secs": 3600,
        "#_of_passengers_on_board": 100,
    }

    dirty = clean.copy()
    dirty["date"] = None
    dirty["#_of_passengers_on_board"] = 999

    (tmp_path / "flights.json").write_text(
        json.dumps([clean, dirty]),
        encoding="utf-8",
    )

    result = analyze_flights(tmp_path)

    assert result["processing"]["total_records"] == 2
    assert result["processing"]["dirty_records"] == 1
    assert result["processing"]["clean_records"] == 1

    assert result["top_destinations"][0]["total_arriving_passengers"] == 100
    assert result["passenger_balances"]["total_arriving_passengers"] == 100


def test_all_records_dirty(tmp_path):
    (tmp_path / "flights.json").write_text(
        json.dumps([{}, {"date": None}]),
        encoding="utf-8",
    )

    result = analyze_flights(tmp_path)

    assert result["processing"]["total_records"] == 2
    assert result["processing"]["dirty_records"] == 2
    assert result["processing"]["clean_records"] == 0
    assert result["top_destinations"] == []
    assert result["passenger_balances"]["total_net_balance"] == 0


def test_invalid_top_n(tmp_path):
    with pytest.raises(ValueError):
        analyze_flights(tmp_path, top_n=0)
