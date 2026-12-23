"""Run and benchmark the complete flight analytics workload."""

import platform
import tracemalloc
from contextlib import redirect_stdout
from pathlib import Path
from time import perf_counter

from flight_analytics.config import (
    DEFAULT_OUTPUT_DIR,
    DIRTY_RATE,
    NUM_CITIES,
    NUM_FILES,
    RANDOM_SEED,
    TOP_DESTINATIONS,
)
from flight_analytics.generator import generate_flights
from flight_analytics.pipeline import analyze_flights
from flight_analytics.reporting import (
    print_analysis_report,
    print_generation_summary,
    write_json_report,
)


def main():
    data_dir = DEFAULT_OUTPUT_DIR
    report_dir = Path("outputs")

    report_dir.mkdir(parents=True, exist_ok=True)

    print("\nFULL WORKLOAD BENCHMARK")
    print("=" * 72)
    print(f"Files requested: {NUM_FILES:,}")
    print(f"City pool: {NUM_CITIES}")
    print(f"Dirty record probability: {DIRTY_RATE * 100:.2f}%")
    print(f"Random seed: {RANDOM_SEED}")
    print(f"Python version: {platform.python_version()}")
    print(f"Operating system: {platform.system()}")

    # Generate the full dataset
    print("\nGenerating flight data...", flush=True)

    start = perf_counter()

    generated = generate_flights(
        output_dir=data_dir,
        num_files=NUM_FILES,
        num_cities=NUM_CITIES,
        dirty_rate=DIRTY_RATE,
        seed=RANDOM_SEED,
    )

    generation_seconds = perf_counter() - start

    print_generation_summary(generated)

    print(f"Generation runtime: {generation_seconds:.2f} seconds")

    write_json_report(
        generated,
        report_dir / "generation_report.json",
    )

    # Analyze the generated dataset
    print("\nAnalyzing flight data...", flush=True)

    result = analyze_flights(
        input_dir=data_dir,
        top_n=TOP_DESTINATIONS,
    )

    analysis_seconds = result["analysis_runtime_ms"] / 1000

    processing = result["processing"]
    balances = result["passenger_balances"]

    # Validate the complete workload
    print("\nValidating full workload...", flush=True)

    files = list(data_dir.rglob("*.json"))

    batch_count = len([path for path in data_dir.glob("batch_*") if path.is_dir()])

    city_count = len((data_dir / "cities.txt").read_text(encoding="utf-8").splitlines())

    expected_batches = (NUM_FILES + NUM_CITIES - 1) // NUM_CITIES

    assert len(files) == NUM_FILES
    assert batch_count == expected_batches
    assert city_count == NUM_CITIES

    assert processing["files_processed"] == NUM_FILES
    assert processing["total_records"] == generated["total_records"]
    assert processing["dirty_records"] == generated["dirty_records"]

    assert NUM_FILES * 50 <= processing["total_records"] <= NUM_FILES * 100

    assert (
        processing["clean_records"] + processing["dirty_records"]
        == processing["total_records"]
    )

    assert len(result["top_destinations"]) == TOP_DESTINATIONS
    assert len(balances["cities"]) == NUM_CITIES

    assert (
        balances["total_arriving_passengers"] == balances["total_departing_passengers"]
    )

    assert balances["total_net_balance"] == 0

    passenger_counts = [
        row["total_arriving_passengers"] for row in result["top_destinations"]
    ]

    assert passenger_counts == sorted(
        passenger_counts,
        reverse=True,
    )

    city_arrivals = {
        row["city"]: row["arriving_passengers"] for row in balances["cities"]
    }

    for row in result["top_destinations"]:
        assert (
            row["total_arriving_passengers"] == city_arrivals[row["destination_city"]]
        )

        assert 1800 <= row["avg_flight_duration_secs"] <= 64800
        assert 1800 <= row["p95_flight_duration_secs"] <= 64800

    print("Full workload reconciliation passed.")

    # Export analytical results
    write_json_report(
        result,
        report_dir / "analysis_report.json",
    )

    with (report_dir / "analysis_report.txt").open("w", encoding="utf-8") as file:
        with redirect_stdout(file):
            print_analysis_report(result)

    # Calculate dataset storage size
    dataset_bytes = sum(path.stat().st_size for path in files)

    dirty_percentage = processing["dirty_records"] / processing["total_records"] * 100

    # Measure memory separately to avoid affecting primary runtime
    print("\nMeasuring analysis memory allocation...", flush=True)

    tracemalloc.start()

    try:
        memory_result = analyze_flights(
            input_dir=data_dir,
            top_n=TOP_DESTINATIONS,
        )

        _, peak_memory = tracemalloc.get_traced_memory()

    finally:
        tracemalloc.stop()

    # Confirm both analysis runs produced identical results
    assert memory_result["processing"] == result["processing"]

    assert memory_result["top_destinations"] == result["top_destinations"]

    assert memory_result["passenger_balances"] == result["passenger_balances"]

    print("Repeated analysis consistency passed.")

    benchmark = {
        "python_version": platform.python_version(),
        "operating_system": platform.platform(),
        "files_generated": len(files),
        "batch_directories": batch_count,
        "city_count": city_count,
        "random_seed": RANDOM_SEED,
        "configured_dirty_rate": DIRTY_RATE,
        "observed_dirty_percentage": dirty_percentage,
        "total_records": processing["total_records"],
        "clean_records": processing["clean_records"],
        "dirty_records": processing["dirty_records"],
        "dataset_size_bytes": dataset_bytes,
        "dataset_size_mib": dataset_bytes / (1024**2),
        "generation_runtime_ms": generation_seconds * 1000,
        "analysis_runtime_ms": result["analysis_runtime_ms"],
        "combined_runtime_ms": (generation_seconds + analysis_seconds) * 1000,
        "generation_records_per_second": (
            processing["total_records"] / generation_seconds
        ),
        "analysis_records_per_second": (processing["total_records"] / analysis_seconds),
        "analysis_files_per_second": (len(files) / analysis_seconds),
        "peak_python_memory_mib": peak_memory / (1024**2),
        "total_arriving_passengers": (balances["total_arriving_passengers"]),
        "total_departing_passengers": (balances["total_departing_passengers"]),
        "total_net_balance": balances["total_net_balance"],
        "maximum_balance": balances["maximum_balance"],
        "minimum_balance": balances["minimum_balance"],
    }

    write_json_report(
        benchmark,
        report_dir / "benchmark_report.json",
    )

    print("\nBENCHMARK RESULTS")
    print("=" * 72)

    print(f"Files generated: {len(files):,}")
    print(f"Batch directories: {batch_count}")
    print(f"City count: {city_count}")
    print(f"Total records: {processing['total_records']:,}")
    print(f"Clean records: {processing['clean_records']:,}")
    print(f"Dirty records: {processing['dirty_records']:,}")
    print(f"Observed dirty percentage: {dirty_percentage:.4f}%")
    print(f"Dataset size: {benchmark['dataset_size_mib']:.2f} MiB")

    print(f"Generation runtime: {benchmark['generation_runtime_ms']:,.2f} ms")

    print(f"Analysis runtime: {benchmark['analysis_runtime_ms']:,.2f} ms")

    print(f"Combined runtime: {benchmark['combined_runtime_ms']:,.2f} ms")

    print(
        f"Generation throughput: "
        f"{benchmark['generation_records_per_second']:,.2f} records/sec"
    )

    print(
        f"Analysis throughput: "
        f"{benchmark['analysis_records_per_second']:,.2f} records/sec"
    )

    print(
        f"File processing throughput: "
        f"{benchmark['analysis_files_per_second']:,.2f} files/sec"
    )

    print(
        f"Peak Python memory allocation: {benchmark['peak_python_memory_mib']:.2f} MiB"
    )

    print(f"Total arriving passengers: {balances['total_arriving_passengers']:,}")

    print(f"Total departing passengers: {balances['total_departing_passengers']:,}")

    print(f"Total net balance: {balances['total_net_balance']}")

    maximum = balances["maximum_balance"]
    minimum = balances["minimum_balance"]

    print(f"Maximum balance: {maximum['city']} ({maximum['net_balance']:+,})")

    print(f"Minimum balance: {minimum['city']} ({minimum['net_balance']:+,})")

    print("\nTOP 5 DESTINATIONS")
    print("=" * 72)

    for row in result["top_destinations"][:5]:
        print(
            f"{row['rank']:>2}. "
            f"{row['destination_city']:<22}"
            f"{row['total_arriving_passengers']:>12,} passengers"
        )

    print("\nGenerated reports:")

    for path in sorted(report_dir.iterdir()):
        if path.is_file():
            print(f"  {path}")

    print("\nFull workload benchmark completed successfully.")


if __name__ == "__main__":
    main()
