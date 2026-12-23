from flight_analytics.balance import (
    aggregate_balances,
    summarize_balances,
)


def flight(origin, destination, passengers):
    return {
        "origin_city": origin,
        "destination_city": destination,
        "#_of_passengers_on_board": passengers,
    }


def test_passenger_balances():
    records = [
        flight("New York", "Chicago", 100),
        flight("Chicago", "Boston", 150),
        flight("Boston", "New York", 200),
        flight("New York", "Chicago", 50),
    ]

    balances = aggregate_balances(records)
    result = summarize_balances(balances)

    assert balances["New York"].net_balance == 50
    assert balances["Chicago"].net_balance == 0
    assert balances["Boston"].net_balance == -50

    assert result["maximum_balance"]["city"] == "New York"
    assert result["minimum_balance"]["city"] == "Boston"

    assert result["total_arriving_passengers"] == 500
    assert result["total_departing_passengers"] == 500
    assert result["total_net_balance"] == 0


def test_empty_balances():
    result = summarize_balances({})

    assert result["cities"] == []
    assert result["maximum_balance"] is None
    assert result["minimum_balance"] is None
    assert result["total_net_balance"] == 0


def test_balance_tie_break():
    records = [
        flight("Chicago", "Boston", 100),
        flight("Boston", "Chicago", 100),
    ]

    result = summarize_balances(aggregate_balances(records))

    assert result["maximum_balance"]["city"] == "Boston"
    assert result["minimum_balance"]["city"] == "Boston"


def test_same_origin_and_destination():
    result = summarize_balances(aggregate_balances([flight("Boston", "Boston", 100)]))

    assert result["cities"][0]["net_balance"] == 0
    assert result["total_arriving_passengers"] == 100
    assert result["total_departing_passengers"] == 100
