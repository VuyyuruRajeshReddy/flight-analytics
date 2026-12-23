"""Default settings for flight generation and analysis."""

from pathlib import Path

DEFAULT_OUTPUT_DIR = Path("data/flights")

NUM_FILES = 5000
MIN_RECORDS = 50
MAX_RECORDS = 100

MIN_CITIES = 100
MAX_CITIES = 200
NUM_CITIES = 150

MIN_DIRTY_RATE = 0.005
MAX_DIRTY_RATE = 0.01
DIRTY_RATE = 0.0075

MIN_DURATION_SECS = 1800
MAX_DURATION_SECS = 64800

MIN_PASSENGERS = 1
MAX_PASSENGERS = 350

TOP_DESTINATIONS = 25
RANDOM_SEED = 42

REQUIRED_FIELDS = (
    "date",
    "origin_city",
    "destination_city",
    "flight_duration_secs",
    "#_of_passengers_on_board",
)
