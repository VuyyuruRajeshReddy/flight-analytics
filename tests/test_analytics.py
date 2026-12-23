import pytest

from flight_analytics.analytics import (
    aggregate_destinations,
    percentile,
    rank_destinations,
)


@pytest.mark.parametrize(
    "values, quantile, expected",
    [
        ([1000, 2000, 3000, 4000, 5000], 0.95, 4800),
        ([1000, 2000], 0.95, 1950),
        ([5000], 0.95, 5000),
        ([3000, 3000, 3000], 0.95, 3000),
        ([3000, 1000, 2000], 0, 1000),
        ([3000, 1000, 2000], 1, 3000),
    ],
)
def test_percentile(values, quantile, expected):
    assert percentile(values, quantile) == pytest.approx(expected)


@pytest.mark.parametrize(
    "values, quantile",
    [
        ([], 0.95),
        ([1000], -0.1),
        ([1000], 1.1),
    ],
)
def test_invalid_percentile(values, quantile):
    with pytest.raises(ValueError):
        percentile(values, quantile)


def flight(city, duration, passengers):
    return {
        "destination_city": city,
        "flight_duration_secs": duration,
        "#_of_passengers_on_board": passengers,
    }


def test_destination_ranking():
    records = [
        flight("Chicago", 1000, 100),
        flight("Chicago", 2000, 150),
        flight("New York", 3000, 200),
        flight("New York", 5000, 150),
        flight("Boston", 4000, 100),
    ]

    ranked = rank_destinations(
        aggregate_destinations(records),
        top_n=2,
    )

    assert len(ranked) == 2
    assert ranked[0]["destination_city"] == "New York"
    assert ranked[0]["total_arriving_passengers"] == 350
    assert ranked[0]["flight_count"] == 2
    assert ranked[0]["avg_flight_duration_secs"] == 4000
    assert ranked[0]["p95_flight_duration_secs"] == pytest.approx(4900)

    assert ranked[1]["destination_city"] == "Chicago"
    assert ranked[1]["total_arriving_passengers"] == 250
    assert ranked[1]["avg_flight_duration_secs"] == 1500
    assert ranked[1]["p95_flight_duration_secs"] == pytest.approx(1950)


def test_ranking_tie_break():
    records = [
        flight("Chicago", 2000, 100),
        flight("Boston", 3000, 100),
    ]

    ranked = rank_destinations(aggregate_destinations(records))

    assert ranked[0]["destination_city"] == "Boston"
    assert ranked[1]["destination_city"] == "Chicago"


def test_empty_destinations():
    assert rank_destinations({}) == []


def test_invalid_top_n():
    with pytest.raises(ValueError):
        rank_destinations({}, top_n=0)


def test_top_25_limit():
    records = [flight(f"City {index}", 3600, index + 1) for index in range(30)]

    ranked = rank_destinations(aggregate_destinations(records))

    assert len(ranked) == 25
    assert ranked[0]["total_arriving_passengers"] == 30
    assert ranked[-1]["total_arriving_passengers"] == 6
