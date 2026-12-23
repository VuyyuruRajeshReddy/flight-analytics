# Flight Analytics

A Python application for generating synthetic flight data, identifying
incomplete records, and analyzing flight durations and passenger movements
across multiple cities.

The application supports configurable data generation, file-by-file
processing, destination rankings, percentile calculations, and passenger
balance analysis. It uses the Python standard library and has no external
runtime dependencies.

## Features

- Generate 5,000 JSON files by default, with 50–100 flight records per file.
- Randomly select cities from a pool of 200 unique city names.
- Introduce null values using a configurable dirty-record probability.
- Recursively discover and process generated JSON files.
- Identify and exclude incomplete records from analytical calculations.
- Rank the top 25 destinations by arriving passenger counts.
- Calculate average and 95th-percentile flight durations.
- Calculate passenger arrivals, departures, and net balances for each city.
- Identify cities with the highest and lowest net passenger balances.
- Measure analysis runtime and export analytical results.
- Provide a command-line interface for generation and analysis.

## Requirements

- Python 3.7 or later is the application compatibility target.
- Python 3.11 or later is recommended for development.
- Git is required when cloning the repository.
- No third-party Python packages are required at runtime.

The application has been developed and locally validated using Python
3.11.9 on Windows. Additional Python versions and operating systems are
included in the GitHub Actions workflow.

## Installation

Clone the repository:

```bash
git clone https://github.com/VuyyuruRajeshReddy/flight-analytics.git
cd flight-analytics
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

Install the application:

```bash
python -m pip install .
```

Verify the installation:

```bash
flight-analytics --help
```

The application can also be executed as a Python module:

```bash
python -m flight_analytics --help
```

### Development installation

To install the application with testing, linting, formatting, and build tools:

```bash
python -m pip install -e ".[dev]"
```

The pinned development dependencies require a newer Python environment
than the application's minimum runtime compatibility target.

## Usage

The application provides three commands:

| Command | Description |
| --- | --- |
| `generate` | Generate synthetic flight JSON files. |
| `analyze` | Analyze an existing flight dataset. |
| `run` | Generate and analyze a dataset in a single command. |

### Generate the default dataset

```bash
flight-analytics generate
```

The default dataset contains 5,000 JSON files under `data/flights/`.

### Generate a smaller dataset

```bash
flight-analytics generate --num-files 250 --num-cities 100 --output-dir data/demo
```

### Analyze an existing dataset

```bash
flight-analytics analyze --input-dir data/flights
```

### Analyze and export results

```bash
flight-analytics analyze --input-dir data/flights --report outputs/analysis_report.json
```

### Generate and analyze in a single command

```bash
flight-analytics run --report outputs/analysis_report.json
```

The `run` command requires an empty or nonexistent generation directory.
Existing datasets are not overwritten.

### Customize generation parameters

```bash
flight-analytics generate --num-files 5000 --num-cities 150 --dirty-rate 0.0075 --seed 42 --output-dir data/custom
```

The dirty rate is expressed as a probability. For example, `0.0075`
represents 0.75%.

### Use the requested Linux-style output directory

```bash
flight-analytics generate --output-dir /tmp/flights
flight-analytics analyze --input-dir /tmp/flights
```

### View command-specific options

```bash
flight-analytics generate --help
flight-analytics analyze --help
flight-analytics run --help
```

## Configuration

Default generation and analysis parameters are defined in
`src/flight_analytics/config.py`.

| Parameter | Default |
| --- | ---: |
| Number of JSON files | 5,000 |
| Minimum records per file | 50 |
| Maximum records per file | 100 |
| Available city names | 200 |
| Selected cities | 150 |
| Supported city count | 100–200 |
| Dirty-record probability | 0.75% |
| Supported dirty-record probability | 0.5–1% |
| Minimum flight duration | 1,800 seconds |
| Maximum flight duration | 64,800 seconds |
| Minimum passengers per flight | 1 |
| Maximum passengers per flight | 350 |
| Top destination count | 25 |
| Random seed | 42 |
| Default data directory | `data/flights/` |

## Data generation

The generator randomly selects a configurable number of cities from the
available city pool. Each JSON file contains between 50 and 100 flight
records associated with a particular origin city.

Flight dates are generated within the current calendar month. Destination
cities are randomly selected from the city pool, excluding the origin city.

### Record structure

Each JSON file contains an array of records.

```json
[
  {
    "date": "2026-12-15",
    "origin_city": "Boston",
    "destination_city": "London",
    "flight_duration_secs": 25200,
    "#_of_passengers_on_board": 215
  },
  {
    "date": "2026-12-18",
    "origin_city": "Boston",
    "destination_city": "Paris",
    "flight_duration_secs": 27000,
    "#_of_passengers_on_board": 189
  }
]
```

| Field | Type | Description |
| --- | --- | --- |
| `date` | String | Flight date in ISO YYYY-MM-DD format. |
| `origin_city` | String | Departure city. |
| `destination_city` | String | Arrival city. |
| `flight_duration_secs` | Integer | Flight duration in seconds. |
| `#_of_passengers_on_board` | Integer | Number of passengers onboard. |

### Generated directory structure

```text
data/flights/
├── cities.txt
├── batch_0001/
│   ├── 12-26-Boston-flights.json
│   ├── 12-26-Chicago-flights.json
│   └── ...
├── batch_0002/
│   └── ...
└── batch_0034/
    └── ...
```

The filenames follow the `MM-YY-origin_city-flights.json` convention.

Batch directories prevent filename collisions when the number of files
exceeds the number of available origin cities within a month.

With the default configuration of 5,000 files and 150 cities, the
generator creates 34 batch directories.

The `cities.txt` file records the selected city pool so that cities
without valid flight activity can still be included in balance calculations.

### Dirty-record generation

Each flight record has an independent probability of being selected as
a dirty record. When selected, one or more required fields are randomly
replaced with JSON null values.

For example:

```json
{
  "date": "2026-12-15",
  "origin_city": "Boston",
  "destination_city": null,
  "flight_duration_secs": 25200,
  "#_of_passengers_on_board": null
}
```

The observed percentage of dirty records can differ from the configured
probability because dirty-record selection is random.

## Application architecture

```mermaid
flowchart TD
    A[Command-line interface] --> B[Flight data generator]
    A --> C[Analysis pipeline]
    B --> D[Batch JSON files]
    B --> E[City pool metadata]
    D --> F[Recursive file discovery]
    F --> G[Record validation and cleaning]
    G --> H[Processing statistics]
    G --> I[Clean flight records]
    I --> J[Destination aggregation]
    I --> K[Passenger balance aggregation]
    E --> K
    J --> L[Top 25 destinations and AVG/P95]
    K --> M[City balances and extrema]
    H --> N[Reconciliation and reporting]
    L --> N
    M --> N
    C --> F
    N --> O[Terminal and JSON results]
```

The application separates data generation, ingestion, analytical
calculations, orchestration, and reporting into individual modules.

During analysis, JSON files are loaded individually rather than loading
the complete dataset into memory. Destination statistics and passenger
balances are updated during a single traversal of the clean records.

Flight durations are retained by destination to support exact percentile
calculations.

## Data analysis

### Record cleaning

A record is classified as dirty if it is not a JSON object or if any
required field is missing or null.

Dirty records are included in the total processed-record count but are
excluded from destination and passenger balance calculations.

The pipeline validates the following relationship:

```text
Total records = Clean records + Dirty records
```

Malformed JSON files and files that do not contain JSON arrays produce
explicit errors rather than being silently ignored.

### Destination ranking

Clean flight records are grouped by destination city. The passenger
counts of all arriving flights are summed for each destination.

Destinations are ranked in descending order of arriving passenger count.
Alphabetical city order is used to resolve equal passenger totals.

The application reports the top 25 destinations by default.

### Average flight duration

The average duration is calculated using the arithmetic mean of all
clean flights arriving at the destination.

```text
AVG = Sum of flight durations / Number of arriving flights
```

Each flight contributes equally to the average. The calculation is not
weighted by passenger count.

### 95th-percentile flight duration

The 95th percentile is calculated using exact linear interpolation over
the sorted flight durations.

For a sorted collection of n flight durations:

```text
position = (n - 1) * 0.95
lower = floor(position)
upper = ceil(position)
fraction = position - lower

P95 = duration[lower]
      + fraction * (duration[upper] - duration[lower])
```

For example:

```text
Flight durations: 1000, 2000, 3000, 4000, 5000
Average:          3000 seconds
P95:              4800 seconds
```

### Passenger balance

All selected cities start with a passenger balance of zero.

For every clean flight:

- The passenger count is subtracted from the origin city.
- The same passenger count is added to the destination city.

The final balance is calculated as:

```text
Net passenger balance = Arriving passengers - Departing passengers
```

A positive balance represents more arrivals than departures. A negative
balance represents more departures than arrivals.

The balances represent net passenger movements, not a physical count of
people present in a city.

The pipeline identifies the maximum and minimum net balances and validates
that the global net balance equals zero.

```text
Total arriving passengers = Total departing passengers
Global net passenger balance = 0
```

## Full workload benchmark

The application was executed using the default workload configuration
on Windows with Python 3.11.9.

### Dataset results

| Metric | Result |
| --- | ---: |
| JSON files generated | 5,000 |
| Batch directories | 34 |
| Selected cities | 150 |
| Total records processed | 374,293 |
| Clean records | 371,458 |
| Dirty records | 2,835 |
| Observed dirty-record percentage | 0.7574% |
| Configured dirty-record probability | 0.75% |
| JSON dataset size | 51.97 MiB |

### Performance results

| Metric | Result |
| --- | ---: |
| Generation runtime | 3,843.26 ms |
| Analysis runtime | 67,778.12 ms |
| Combined generation and analysis runtime | 71,621.38 ms |
| Generation throughput | 97,389.48 records/sec |
| Analysis throughput | 5,522.33 records/sec |
| File processing throughput | 73.77 files/sec |
| Peak traced Python memory allocation | 16.96 MiB |

Analysis runtime includes file discovery, JSON loading, record cleaning,
aggregation, destination ranking, percentile calculations, passenger
balance calculations, and reconciliation.

Generation, report serialization, terminal rendering, and the separate
memory-profiling run are excluded from the primary analysis runtime.

Memory allocation was measured in a separate analysis run using
`tracemalloc`. The reported value represents traced Python allocations,
not total operating-system process memory.

Both analysis runs produced identical analytical results.

The benchmark represents one local execution. Performance may vary
depending on hardware, filesystem behavior, caching, and operating system.

### Top five destinations

The complete analysis reports 25 destination cities. The first five
destinations from the benchmark were:

| Rank | Destination | Arriving passengers |
| ---: | --- | ---: |
| 1 | Milan | 459,552 |
| 2 | Medellin | 455,292 |
| 3 | Lyon | 454,989 |
| 4 | Bilbao | 454,694 |
| 5 | Lucknow | 454,469 |

Average and P95 flight durations for all 25 destinations are available
in the generated analysis reports.

### Passenger balance results

| Metric | Result |
| --- | ---: |
| Total arriving passengers | 65,230,997 |
| Total departing passengers | 65,230,997 |
| Global net passenger balance | 0 |
| Cities included in balance analysis | 150 |
| Maximum balance city | Cartagena |
| Maximum net balance | +49,171 |
| Minimum balance city | Phnom Penh |
| Minimum net balance | -47,223 |

All full-workload reconciliation checks passed.

### Reproduce the benchmark

Install the application and run:

```bash
python scripts/benchmark.py
```

The benchmark uses the default workload configuration and requires an
empty or nonexistent `data/flights/` directory.

It does not overwrite existing flight datasets. Move or archive an
existing dataset before running a new full benchmark.

## Generated reports

The full benchmark creates the following files:

```text
outputs/
├── generation_report.json
├── analysis_report.json
├── analysis_report.txt
└── benchmark_report.json
```

| Report | Contents |
| --- | --- |
| `generation_report.json` | Generated file and record counts. |
| `analysis_report.json` | Processing statistics, runtime, top destinations, AVG/P95, and city balances. |
| `analysis_report.txt` | Human-readable analytical results. |
| `benchmark_report.json` | Runtime, throughput, memory allocation, dataset size, and reconciliation results. |

Generated datasets, reports, virtual environments, and distribution
artifacts are excluded from version control.

## Project structure

```text
flight-analytics/
├── .github/
│   └── workflows/
│       └── ci.yml
├── scripts/
│   ├── benchmark.py
│   └── smoke_test.py
├── src/
│   └── flight_analytics/
│       ├── __init__.py
│       ├── __main__.py
│       ├── analytics.py
│       ├── balance.py
│       ├── cities.py
│       ├── cli.py
│       ├── config.py
│       ├── generator.py
│       ├── pipeline.py
│       ├── reader.py
│       └── reporting.py
├── tests/
│   ├── test_analytics.py
│   ├── test_balance.py
│   ├── test_cities.py
│   ├── test_cli.py
│   ├── test_generator.py
│   ├── test_pipeline.py
│   └── test_reader.py
├── .gitignore
├── pyproject.toml
└── README.md
```

### Module responsibilities

| Module | Responsibility |
| --- | --- |
| `config.py` | Default workload and analysis parameters. |
| `cities.py` | City pool and random city selection. |
| `generator.py` | Synthetic flight generation and dirty-record injection. |
| `reader.py` | Recursive JSON ingestion and record cleaning. |
| `analytics.py` | Destination ranking and flight duration statistics. |
| `balance.py` | Passenger arrivals, departures, and net balances. |
| `pipeline.py` | Integrated analysis, runtime measurement, and reconciliation. |
| `reporting.py` | Terminal output and JSON report generation. |
| `cli.py` | Command-line arguments and application execution. |
| `__main__.py` | Python module entry point. |

## Testing

The automated test suite covers:

- City selection and configuration boundaries.
- Flight generation and JSON record structure.
- Random seed reproducibility.
- Null and missing-field detection.
- Recursive file discovery.
- Invalid JSON and invalid file structure handling.
- Average and percentile calculations.
- Destination ranking and deterministic tie-breaking.
- Passenger balance calculations.
- Cities with no valid flight activity.
- Record and passenger reconciliation.
- Command-line execution and report generation.

Run the test suite:

```bash
python -m pytest -v
```

The locally validated test suite contains 69 passing tests.

Run code quality checks:

```bash
python -m ruff check src tests scripts
python -m ruff format --check src tests scripts
```

Run the end-to-end smoke test:

```bash
python scripts/smoke_test.py
```

The smoke test generates and analyzes a temporary dataset and validates
record counts, destination rankings, city balances, and reconciliation.

## Packaging

The application uses a `src` package layout with setuptools and
`pyproject.toml`.

Build the wheel and source distributions:

```bash
python -m build
```

The distributions are created under `dist/`.

```text
dist/
├── flight_analytics-0.1.0-py3-none-any.whl
└── flight_analytics-0.1.0.tar.gz
```

Install from the wheel:

```bash
python -m pip install dist/flight_analytics-0.1.0-py3-none-any.whl
```

Install from the source distribution:

```bash
python -m pip install dist/flight_analytics-0.1.0.tar.gz
```

Both distribution formats were successfully built, installed into
independent virtual environments, and validated through CLI execution
and end-to-end smoke tests using Python 3.11.9.

## Continuous integration

The GitHub Actions workflow is defined in `.github/workflows/ci.yml`.

It is configured to perform:

- Dependency validation.
- Ruff linting and formatting checks.
- Automated tests on Windows and Linux.
- End-to-end smoke tests.
- Runtime compatibility checks for Python 3.7–3.10.
- Development validation for Python 3.11–3.14.
- Wheel and source distribution builds.
- Installed-package validation.
- Distribution artifact uploads.

Local validation has been completed. Remote workflow execution is
required to confirm the configured cross-platform and Python-version
compatibility checks.

## Design decisions and limitations

| Decision | Rationale |
| --- | --- |
| Python standard library | Avoid unnecessary runtime dependencies. |
| Configurable output directory | Support different operating systems and execution environments. |
| Numbered batch directories | Prevent duplicate filenames from overwriting existing files. |
| Fixed default random seed | Make synthetic data generation reproducible within the same month and compatible Python environment. |
| Whole-record exclusion | Prevent incomplete records from affecting analytical results. |
| File-by-file processing | Avoid loading the entire JSON dataset into memory. |
| Single-pass aggregation | Calculate destination and passenger statistics without repeatedly reading the dataset. |
| Exact percentile calculation | Avoid approximation errors in P95 results. |
| City pool metadata | Include selected cities with zero valid flight activity. |
| Deterministic tie-breaking | Produce consistent rankings and extrema when values are equal. |

The application generates synthetic data rather than modeling actual
airline schedules, route distances, or passenger demand.

Data cleaning focuses on null and missing required fields, consistent
with the generated dataset. Comprehensive type and range validation
for arbitrary external datasets is outside the current scope.

Exact percentile calculations retain flight durations in memory.
For substantially larger datasets, alternative percentile algorithms
or external aggregation systems could be evaluated.

The implementation processes files sequentially. Concurrent processing
could be evaluated for larger workloads, but no performance improvement
is claimed without a controlled benchmark.

Python 3.7 compatibility is a declared runtime target. Local execution
has been verified on Python 3.11.9; additional compatibility results
depend on the configured CI workflow.
