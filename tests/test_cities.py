import random

import pytest

from flight_analytics.cities import CITIES, select_cities


def test_city_pool_is_unique():
    assert len(CITIES) == 200
    assert len(set(CITIES)) == 200


@pytest.mark.parametrize("count", [100, 150, 200])
def test_select_cities(count):
    cities = select_cities(count, random.Random(42))

    assert len(cities) == count
    assert len(set(cities)) == count
    assert set(cities).issubset(set(CITIES))


@pytest.mark.parametrize("count", [0, 99, 201])
def test_invalid_city_count(count):
    with pytest.raises(ValueError):
        select_cities(count, random.Random(42))


def test_city_selection_is_reproducible():
    first = select_cities(150, random.Random(42))
    second = select_cities(150, random.Random(42))

    assert first == second
