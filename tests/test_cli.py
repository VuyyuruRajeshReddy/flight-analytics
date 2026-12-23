import json
import subprocess
import sys

from flight_analytics.cli import main


def test_generate_and_analyze(tmp_path, capsys):
    data_dir = tmp_path / "flights"
    report = tmp_path / "reports" / "analysis.json"

    assert (
        main(
            [
                "generate",
                "--output-dir",
                str(data_dir),
                "--num-files",
                "5",
                "--num-cities",
                "100",
            ]
        )
        == 0
    )

    assert len(list(data_dir.rglob("*.json"))) == 5

    assert (
        main(
            [
                "analyze",
                "--input-dir",
                str(data_dir),
                "--report",
                str(report),
            ]
        )
        == 0
    )

    result = json.loads(report.read_text(encoding="utf-8"))

    assert result["processing"]["files_processed"] == 5
    assert result["passenger_balances"]["total_net_balance"] == 0
    assert len(result["passenger_balances"]["cities"]) == 100

    output = capsys.readouterr().out

    assert "FLIGHT DATA GENERATION" in output
    assert "TOP DESTINATION CITIES" in output
    assert "CITY PASSENGER BALANCES" in output
    assert "Analysis runtime:" in output


def test_combined_run(tmp_path):
    data_dir = tmp_path / "flights"

    assert (
        main(
            [
                "run",
                "--output-dir",
                str(data_dir),
                "--num-files",
                "2",
            ]
        )
        == 0
    )

    assert len(list(data_dir.rglob("*.json"))) == 2


def test_missing_input(tmp_path, capsys):
    assert (
        main(
            [
                "analyze",
                "--input-dir",
                str(tmp_path / "missing"),
            ]
        )
        == 1
    )

    assert "Error:" in capsys.readouterr().err


def test_invalid_city_count(tmp_path, capsys):
    assert (
        main(
            [
                "generate",
                "--output-dir",
                str(tmp_path / "flights"),
                "--num-cities",
                "99",
            ]
        )
        == 1
    )

    assert "Error:" in capsys.readouterr().err


def test_report_location_protection(tmp_path):
    assert (
        main(
            [
                "run",
                "--output-dir",
                str(tmp_path),
                "--report",
                str(tmp_path / "report.json"),
                "--num-files",
                "1",
            ]
        )
        == 1
    )

    assert not list(tmp_path.rglob("*.json"))


def test_module_entry_point():
    result = subprocess.run(
        [sys.executable, "-m", "flight_analytics", "--help"],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "generate" in result.stdout
    assert "analyze" in result.stdout
    assert "run" in result.stdout
