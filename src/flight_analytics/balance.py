"""Calculate passenger arrivals, departures and net city balances."""

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List


@dataclass
class CityBalance:
    """Maintain passenger movement totals for a city."""

    arrivals: int = 0
    departures: int = 0

    @property
    def net_balance(self) -> int:
        """Return arrivals minus departures."""
        return self.arrivals - self.departures


def update_balance(
    balances: Dict[str, CityBalance],
    record: Dict[str, Any],
) -> None:
    """Update passenger balances using a single flight record."""
    origin = record["origin_city"]
    destination = record["destination_city"]
    passengers = record["#_of_passengers_on_board"]

    if origin not in balances:
        balances[origin] = CityBalance()

    if destination not in balances:
        balances[destination] = CityBalance()

    balances[origin].departures += passengers
    balances[destination].arrivals += passengers


def aggregate_balances(
    records: Iterable[Dict[str, Any]],
) -> Dict[str, CityBalance]:
    """Calculate passenger balances for all observed cities."""
    balances: Dict[str, CityBalance] = {}

    for record in records:
        update_balance(balances, record)

    return balances


def summarize_balances(
    balances: Dict[str, CityBalance],
) -> Dict[str, Any]:
    """Return city balances and the maximum and minimum balances."""
    cities: List[Dict[str, Any]] = []

    for city, stats in sorted(balances.items()):
        cities.append(
            {
                "city": city,
                "arriving_passengers": stats.arrivals,
                "departing_passengers": stats.departures,
                "net_balance": stats.net_balance,
            }
        )

    maximum = None
    minimum = None

    if cities:
        maximum = min(
            cities,
            key=lambda row: (-row["net_balance"], row["city"]),
        )

        minimum = min(
            cities,
            key=lambda row: (row["net_balance"], row["city"]),
        )

    return {
        "cities": cities,
        "maximum_balance": maximum,
        "minimum_balance": minimum,
        "total_arriving_passengers": sum(row["arriving_passengers"] for row in cities),
        "total_departing_passengers": sum(
            row["departing_passengers"] for row in cities
        ),
        "total_net_balance": sum(row["net_balance"] for row in cities),
    }
