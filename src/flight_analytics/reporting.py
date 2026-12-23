"""Display flight analysis results and export JSON reports."""

import json
from pathlib import Path
from typing import Any, Dict


def print_generation_summary(result: Dict[str, int]) -> None:
    """Display synthetic data generation counts."""
    print("\nFLIGHT DATA GENERATION")
    print("=" * 72)

    print(f"Files generated: {result['files_created']:,}")
    print(f"Total records: {result['total_records']:,}")
    print(f"Dirty records: {result['dirty_records']:,}")

    dirty_percentage = (
        result["dirty_records"] / result["total_records"] * 100
        if result["total_records"]
        else 0
    )

    print(f"Dirty records percentage: {dirty_percentage:.4f}%")


def print_analysis_report(result: Dict[str, Any]) -> None:
    """Display the complete flight analysis report."""
    processing = result["processing"]
    balances = result["passenger_balances"]

    print("\nFLIGHT DATA ANALYSIS")
    print("=" * 72)

    print(f"Files processed: {processing['files_processed']:,}")
    print(f"Total records processed: {processing['total_records']:,}")
    print(f"Clean records: {processing['clean_records']:,}")
    print(f"Dirty records: {processing['dirty_records']:,}")

    print(f"Analysis runtime: {result['analysis_runtime_ms']:,.2f} ms")

    print("\nTOP DESTINATION CITIES")
    print("=" * 88)

    print(
        f"{'Rank':<6}"
        f"{'Destination':<24}"
        f"{'Passengers':>14}"
        f"{'Flights':>10}"
        f"{'AVG (secs)':>16}"
        f"{'P95 (secs)':>16}"
    )

    print("-" * 86)

    for row in result["top_destinations"]:
        print(
            f"{row['rank']:<6}"
            f"{row['destination_city']:<24}"
            f"{row['total_arriving_passengers']:>14,}"
            f"{row['flight_count']:>10,}"
            f"{row['avg_flight_duration_secs']:>16,.2f}"
            f"{row['p95_flight_duration_secs']:>16,.2f}"
        )

    print("\nCITY PASSENGER BALANCES")
    print("=" * 72)

    print(f"{'City':<26}{'Arrivals':>15}{'Departures':>15}{'Net balance':>16}")

    print("-" * 72)

    for row in balances["cities"]:
        print(
            f"{row['city']:<26}"
            f"{row['arriving_passengers']:>15,}"
            f"{row['departing_passengers']:>15,}"
            f"{row['net_balance']:>+16,}"
        )

    print("\nPASSENGER BALANCE SUMMARY")
    print("=" * 72)

    print(f"Total arriving passengers: {balances['total_arriving_passengers']:,}")

    print(f"Total departing passengers: {balances['total_departing_passengers']:,}")

    print(f"Total net balance: {balances['total_net_balance']:,}")

    maximum = balances["maximum_balance"]
    minimum = balances["minimum_balance"]

    if maximum is not None:
        print(f"Maximum balance: {maximum['city']} ({maximum['net_balance']:+,})")

    if minimum is not None:
        print(f"Minimum balance: {minimum['city']} ({minimum['net_balance']:+,})")

    if not balances["cities"]:
        print("No clean flight records available for analysis.")


def write_json_report(
    result: Dict[str, Any],
    report_path: Path,
) -> None:
    """Export analysis results as a formatted JSON report."""
    report_path = Path(report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with report_path.open("w", encoding="utf-8") as file:
        json.dump(
            result,
            file,
            indent=2,
            ensure_ascii=False,
        )
        file.write("\n")
