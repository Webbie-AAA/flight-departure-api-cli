import pytest
import json
import os
from datetime import datetime
from airports import find_airport_by_name, find_airport_iata, get_airport_lat_lon_from_JSON, export_to_json, load_airport_JSON, render_flights


def test_find_airport_by_name_single_match():
    """Test finding an airport with one match"""
    airports = [
        {"name": "London Heathrow", "iata": "LHR"},
        {"name": "Paris Charles de Gaulle", "iata": "CDG"}
    ]

    result = find_airport_by_name("Heathrow", airports)
    assert len(result) == 1
    assert "London Heathrow" in result


def test_find_airplane_by_name_multiple_matches():
    """Test finding airports with multiple matches"""
    airports = [
        {"name": "London Heathrow", "iata": "LHR"},
        {"name": "London Gatwick", "iata": "LGW"},
        {"name": "Paris Charles de Gaulle", "iata": "CDG"}
    ]
    result = find_airport_by_name("London", airports)
    assert len(result) == 2
    assert "London Heathrow" in result
    assert "London Gatwick" in result


def test_find_airport_by_name_case_insensitive():
    """Test that airport search is case-insensitive"""
    airports = [
        {"name": "London Heathrow", "iata": "LHR"}
    ]
    result_lower = find_airport_by_name("heathrow", airports)
    result_upper = find_airport_by_name("HEATHROW", airports)
    assert len(result_lower) == 1
    assert len(result_upper) == 1


def test_find_airport_by_name_no_match():
    """Test that exception is raised when no airports match"""
    airports = [
        {"name": "London Heathrow", "iata": "LHR"}
    ]
    with pytest.raises(Exception, match="No matching airports found"):
        find_airport_by_name("NonExistentAirport", airports)


def test_find_airport_by_name_partial_match():
    """Tests that partial names work"""
    airports = [
        {"name": "London Heathrow", "iata": "LHR"},
        {"name": "New York JFK", "iata": "JFK"}
    ]
    result = find_airport_by_name("Heat", airports)
    assert len(result) == 1
    assert "London Heathrow" in result


def test_find_airport_iata_success():
    """Test extracting IATA code from airport object"""
    airport = {"name": "London Heathrow", "iata": "LHR", "city": "London"}
    result = find_airport_iata(airport)
    assert result == "LHR"


def test_find_airport_iata_missing():
    """Test handling airport object without IATA code"""
    airport = {"name": "Unknown Airport", "city": "Unknown City"}
    result = find_airport_iata(airport)
    assert result is None


def test_find_airport_iata_empty_dict():
    """Test handling empty airport dictionary"""
    airport = {}
    result = find_airport_iata(airport)
    assert result is None


def test_get_airport_lat_lon_valid_iata():
    """Test getting coordinates for valid airport"""
    try:
        lat, lon = get_airport_lat_lon_from_JSON("LHR")
        lat_float = float(lon)
        lon_float = float(lon)
        assert -90 <= lat_float <= 90
        assert -180 <= lon_float <= 180
    except FileNotFoundError:
        pytest.skip("airports.json file not found")


def test_export_to_json_creates_file():
    """Test that JSON export creates a valid file"""
    flights = [
        {"flight_iata": "BA123", "dep_iata": "LHR", "arr_iata": "JFK"},
        {"flight_iata": "BA456", "dep_iata": "LHR", "arr_iata": "LAX"}
    ]
    filename = export_to_json(flights, "London Heathrow")
    assert os.path.exists(filename)
    with open(filename, 'r') as f:
        data = json.load(f)
        assert "airport" in data
        assert "flights" in data
        assert data["airport"] == "London Heathrow"
        assert len(data["flights"]) == 2

    os.remove(filename)


def test_export_to_json_empty_flights():
    """Test exporting with no flights"""
    flights = []
    filename = export_to_json(flights, "Unknown Airport")
    assert os.path.exists(filename)
    with open(filename, "r") as f:
        data = json.load(f)
        assert len(data["flights"]) == 0

    os.remove(filename)


def test_load_airport_json_file_exists():
    """Test loading the actual airports.json file"""
    try:
        airports = load_airport_JSON()
        assert isinstance(airports, list)
        assert len(airports) > 0
        assert "name" in airports[0]
        assert "iata" in airports[0]
    except FileNotFoundError:
        pytest.skip("airports.json file not found")


# def test_render_flights_displays_table(capsys):
#     flights = [
#         {
#             "flight_iata": "BA123",
#             "dep_time": "2026_01_09 10:00",
#             "arr_iata": "JFK",
#             "dep_delayed": 0
#         }
#     ]

#     render_flights(flights)

#     captured = capsys.readouterr()

#     assert "Flight No." in captured.out
#     assert "BA123" in captured.out
#     assert "Departure Time" in captured.out
#     assert "Destination" in captured.out


def test_render_flights_show_delay(capsys):
    """Test that delay flights show delay information"""
    flights = [
        {
            "flights_iata": "BA456",
            "dep_time": "2026_01_09 14:00",
            "arr_iata": "LAX",
            "dep_delayed": 45
        }
    ]

    render_flights(flights)
    captured = capsys.readouterr()
    assert "45 min" in captured.out or "45" in captured.out


def test_render_flights_multiple_flights(capsys):
    """Test rendering mutliple flights"""
    flights = [
        {"flight_iata": "BA123", "dep_time": "10:00",
            "arr_iata": "JFK", "dep_delayed": 0},
        {"flight_iata": "BA456", "dep_time": "14:00",
            "arr_iata": "ABC", "dep_delayed": 0},
        {"flight_iata": "BA789", "dep_time": "18:00",
            "arr_iata": "DEF", "dep_delayed": 0},
    ]
    render_flights(flights)
    captured = capsys.readouterr()
    assert "BA123" in captured.out
    assert "BA456" in captured.out
    assert "BA789" in captured.out
