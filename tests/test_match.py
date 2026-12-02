from gmina_sync.transport.match import match_stops, stop_direction
import pytest


@pytest.fixture
def stops():
    return [
        {"id": 1, "name": "Spacerowa", "loc": "Częstochowa", "dir": "Rędziny"},
        {"id": 2, "name": "Spacerowa", "loc": "Częstochowa", "dir": "Częstochowa"},
        {"id": 3, "name": "Nowe 1", "loc": "Rudniki", "dir": "Rędziny"},
        {"id": 4, "name": "Nowe 1", "loc": "Rudniki", "dir": "Częstochowa"},
    ]


@pytest.mark.parametrize("header,expected_direction", [
    ("CZĘSTOCHOWA", "Częstochowa"),
    ("CZĘSTOCHOWA PL. DASZYŃSKIEGO", "Częstochowa"),
    ("RĘDZINY", "Rędziny"),
    ("KAROLINA", "Rędziny"),
    ("MARIANKA RĘDZIŃSKA", "Rędziny"),
    ("KONIN", "Rędziny")
])
def test_stop_direction(header, expected_direction):
    assert stop_direction(header) == expected_direction


def test_stop_direction_none_direction():
    with pytest.raises(AttributeError):
        stop_direction(None)


@pytest.mark.parametrize("direction, expected_id", [
    ("Częstochowa", [2]),
    ("Rędziny", [1])
])
def test_match_stops_by_name_and_direction(direction, expected_id, stops):
    result = match_stops("SPACEROWA", direction, stops)
    assert [s["id"] for s in result] == expected_id


@pytest.mark.parametrize("direction, expected_id", [
    ("Częstochowa", [4]),
    ("Rędziny", [3])
])
def test_match_stops_by_alias(stops, direction, expected_id):
    result = match_stops("RUDNIKI NOWE I", direction, stops)
    assert [s["id"] for s in result] == expected_id


def test_match_stops_duplicated_name():
    stops_duplicated = [
        {"id": 1, "name": "Spacerowa", "loc": "Częstochowa", "dir": "Rędziny"},
        {"id": 2, "name": "Spacerowa", "loc": "Częstochowa", "dir": "Rędziny"},
    ]
    result = match_stops("Spacerowa", "Rędziny", stops_duplicated)
    assert [s["id"] for s in result] == [1, 2]


def test_match_stops_no_match(stops):
    assert match_stops("NIEISTNIEJĄCY", "Rędziny", stops) == []


def test_match_stops_case_insensitive(stops):
    result = match_stops("spacerowa", "Częstochowa", stops)
    assert [s["id"] for s in result] == [2]


def test_match_stops_empty_database():
    result = match_stops("spacerowa", "Częstochowa", [])
    assert result == []
