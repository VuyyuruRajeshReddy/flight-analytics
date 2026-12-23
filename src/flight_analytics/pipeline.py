"""Run destination and passenger balance analytics in a single pass."""

from dataclasses import asdict
from pathlib import Path
from time import perf_counter
from typing import Any, Dict, Iterator

from flight_analytics.analytics import (
    aggregate_destinations,
    rank_destinations,
)
from flight_analytics.balance import (
    CityBalance,
    summarize_balances,
    update_balance,
)
from flight_analytics.config import DEFAULT_OUTPUT_DIR, TOP_DESTINATIONS
from flight_analytics.reader import ProcessingStats, read_clean_records


def analyze_flights(
    input_dir: Path = DEFAULT_OUTPUT_DIR,
    top_n: int = TOP_DESTINATIONS,
) -> Dict[str, Any]:
    """Analyze flight records and return the complete results."""
    if top_n <= 0:
        raise ValueError("Number of destinations must be positive.")

    start = perf_counter()

    stats = ProcessingStats()
    balances: Dict[str, CityBalance] = {}

    city_file = Path(input_dir) / "cities.txt"

    if city_file.is_file():
        for city in city_file.read_text(encoding="utf-8").splitlines():
            city = city.strip()
            if city:
                balances[city] = CityBalance()

    def process_records() -> Iterator[Dict[str, Any]]:
        for record in read_clean_records(input_dir, stats):
            update_balance(balances, record)
            yield record

    destinations = aggregate_destinations(process_records())

    ranked_destinations = rank_destinations(destinations, top_n=top_n)

    passenger_balances = summarize_balances(balances)

    if stats.total_records != stats.clean_records + stats.dirty_records:
        raise RuntimeError("Record count reconciliation failed.")

    if passenger_balances["total_net_balance"] != 0:
        raise RuntimeError("Passenger balance reconciliation failed.")

    result = {
        "processing": asdict(stats),
        "top_destinations": ranked_destinations,
        "passenger_balances": passenger_balances,
    }

    result["analysis_runtime_ms"] = (perf_counter() - start) * 1000

    return result
