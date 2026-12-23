"""Verify package installation and end-to-end runtime compatibility."""

import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def main():
    with TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        data_dir = root / "flights"
        report_path = root / "analysis.json"

        subprocess.run(
            [
                sys.executable,
                "-m",
                "flight_analytics",
                "run",
                "--output-dir",
                str(data_dir),
                "--num-files",
                "10",
                "--num-cities",
                "100",
                "--report",
                str(report_path),
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        with report_path.open(encoding="utf-8") as file:
            result = json.load(file)

        processing = result["processing"]
        balances = result["passenger_balances"]

        assert len(list(data_dir.rglob("*.json"))) == 10
        assert processing["files_processed"] == 10
        assert 500 <= processing["total_records"] <= 1000

        assert (
            processing["clean_records"] + processing["dirty_records"]
            == processing["total_records"]
        )

        assert len(result["top_destinations"]) == 25
        assert len(balances["cities"]) == 100

        assert (
            balances["total_arriving_passengers"]
            == balances["total_departing_passengers"]
        )

        assert balances["total_net_balance"] == 0
        assert result["analysis_runtime_ms"] >= 0

        print("Python version:", sys.version.split()[0])
        print("Files processed:", processing["files_processed"])
        print("Total records:", processing["total_records"])
        print("Clean records:", processing["clean_records"])
        print("Dirty records:", processing["dirty_records"])
        print("Passenger balance reconciliation passed.")
        print("Runtime compatibility smoke test passed.")


if __name__ == "__main__":
    main()
