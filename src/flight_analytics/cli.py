"""Command-line interface for flight generation and analysis."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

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


def add_generation_arguments(
    parser: argparse.ArgumentParser,
) -> None:
    """Add arguments shared by generation commands."""
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for generated JSON files.",
    )

    parser.add_argument(
        "--num-files",
        type=int,
        default=NUM_FILES,
        help="Number of JSON files to generate.",
    )

    parser.add_argument(
        "--num-cities",
        type=int,
        default=NUM_CITIES,
        help="Number of cities in the flight pool (100-200).",
    )

    parser.add_argument(
        "--dirty-rate",
        type=float,
        default=DIRTY_RATE,
        help="Probability of a dirty record (0.005-0.01).",
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=RANDOM_SEED,
        help="Random seed for reproducible generation.",
    )


def add_analysis_arguments(
    parser: argparse.ArgumentParser,
) -> None:
    """Add arguments shared by analysis commands."""
    parser.add_argument(
        "--top-n",
        type=int,
        default=TOP_DESTINATIONS,
        help="Number of top destination cities to report.",
    )

    parser.add_argument(
        "--report",
        type=Path,
        help="Optional path for a JSON analysis report.",
    )


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="flight-analytics",
        description=(
            "Generate synthetic flight data and analyze "
            "passenger movements and flight durations."
        ),
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    generate = commands.add_parser(
        "generate",
        help="Generate synthetic flight JSON files.",
    )
    add_generation_arguments(generate)

    analyze = commands.add_parser(
        "analyze",
        help="Analyze existing flight JSON files.",
    )

    analyze.add_argument(
        "--input-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory containing flight JSON files.",
    )
    add_analysis_arguments(analyze)

    run = commands.add_parser(
        "run",
        help="Generate and analyze flight data.",
    )
    add_generation_arguments(run)
    add_analysis_arguments(run)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Execute the requested command."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command in ("analyze", "run"):
            if args.top_n <= 0:
                raise ValueError("Number of destinations must be positive.")

            input_dir = args.output_dir if args.command == "run" else args.input_dir

            if args.report is not None:
                data_path = input_dir.resolve()
                report_path = args.report.resolve()

                if report_path == data_path or data_path in report_path.parents:
                    raise ValueError(
                        "Report must be outside the flight data directory."
                    )

        if args.command in ("generate", "run"):
            generated = generate_flights(
                output_dir=args.output_dir,
                num_files=args.num_files,
                num_cities=args.num_cities,
                dirty_rate=args.dirty_rate,
                seed=args.seed,
            )

            print_generation_summary(generated)
            print(f"Output directory: {args.output_dir}")

        if args.command in ("analyze", "run"):
            result = analyze_flights(
                input_dir=input_dir,
                top_n=args.top_n,
            )

            print_analysis_report(result)

            if args.report is not None:
                write_json_report(result, args.report)
                print(f"\nJSON report saved to: {args.report}")

    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0
