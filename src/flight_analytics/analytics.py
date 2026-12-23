"""Calculate destination rankings and flight duration statistics."""

import math
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List

from flight_analytics.config import TOP_DESTINATIONS


@dataclass
class DestinationStats:
    """Maintain passenger totals and durations for a destination."""

    arriving_passengers: int = 0
    durations: List[int] = field(default_factory=list)


def percentile(values: List[int], quantile: float) -> float:
    """Calculate a percentile using linear interpolation."""
    if not values:
        raise ValueError("Cannot calculate percentile of an empty list.")

    if not 0 <= quantile <= 1:
        raise ValueError("Quantile must be between 0 and 1.")

    ordered = sorted(values)

    position = (len(ordered) - 1) * quantile
    lower = math.floor(position)
    upper = math.ceil(position)

    if lower == upper:
        return float(ordered[lower])

    fraction = position - lower

    return ordered[lower] + fraction * (ordered[upper] - ordered[lower])


def aggregate_destinations(
    records: Iterable[Dict[str, Any]],
) -> Dict[str, DestinationStats]:
    """Aggregate arriving passengers and durations by destination."""
    destinations: Dict[str, DestinationStats] = {}

    for record in records:
        city = record["destination_city"]

        if city not in destinations:
            destinations[city] = DestinationStats()

        stats = destinations[city]

        stats.arriving_passengers += record["#_of_passengers_on_board"]

        stats.durations.append(record["flight_duration_secs"])

    return destinations


def rank_destinations(
    destinations: Dict[str, DestinationStats],
    top_n: int = TOP_DESTINATIONS,
) -> List[Dict[str, Any]]:
    """Rank destinations by passengers and calculate duration statistics."""
    if top_n <= 0:
        raise ValueError("Number of destinations must be positive.")

    ranked = sorted(
        destinations.items(),
        key=lambda item: (
            -item[1].arriving_passengers,
            item[0],
        ),
    )

    results = []

    for rank, (city, stats) in enumerate(ranked[:top_n], start=1):
        average = sum(stats.durations) / len(stats.durations)

        results.append(
            {
                "rank": rank,
                "destination_city": city,
                "total_arriving_passengers": stats.arriving_passengers,
                "flight_count": len(stats.durations),
                "avg_flight_duration_secs": average,
                "p95_flight_duration_secs": percentile(stats.durations, 0.95),
            }
        )

    return results
