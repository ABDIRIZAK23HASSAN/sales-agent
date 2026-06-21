"""
Unit tests for inventory tools.
Run with:  python -m pytest tests/ -v
"""
import json
import os
import sqlite3
import sys
import tempfile
import pytest

# Patch DB_PATH before importing tools
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture(autouse=True)
def temp_db(monkeypatch, tmp_path):
    """Create a minimal in-memory SQLite DB for testing."""
    db_file = tmp_path / "test_vehicles.db"
    conn = sqlite3.connect(str(db_file))
    conn.execute("""
        CREATE TABLE vehicles (
            id INTEGER, url TEXT, region TEXT, region_url TEXT,
            price INTEGER, year INTEGER, manufacturer TEXT, model TEXT,
            condition TEXT, cylinders TEXT, fuel TEXT, odometer INTEGER,
            title_status TEXT, transmission TEXT, vin TEXT, drive TEXT,
            size TEXT, type TEXT, paint_color TEXT, image_url TEXT,
            description TEXT, county TEXT, state TEXT, lat REAL, long REAL,
            posting_date TEXT
        )
    """)
    conn.executemany(
        "INSERT INTO vehicles VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [
            (1, "", "", "", 15000, 2019, "Honda", "Civic", "good", "4 cylinders",
             "gas", 45000, "clean", "automatic", "VIN1", "fwd",
             "compact", "sedan", "blue", "", "2019 Honda Civic", "", "CA", 34.0, -118.0, "2024-01-01T00:00:00"),
            (2, "", "", "", 8500, 2015, "Toyota", "Camry", "fair", "4 cylinders",
             "gas", 120000, "clean", "automatic", "VIN2", "fwd",
             "mid-size", "sedan", "silver", "", "2015 Toyota Camry", "", "TX", 30.0, -97.0, "2024-01-02T00:00:00"),
            (3, "", "", "", 35000, 2022, "Ford", "F-150", "excellent", "8 cylinders",
             "gas", 12000, "clean", "automatic", "VIN3", "4wd",
             "full-size", "pickup", "red", "", "2022 Ford F-150", "", "CA", 37.0, -122.0, "2024-01-03T00:00:00"),
            (4, "", "", "", 45000, 2023, "Tesla", "Model 3", "like new", "other",
             "electric", 5000, "clean", "automatic", "VIN4", "awd",
             "mid-size", "sedan", "white", "", "2023 Tesla Model 3", "", "CA", 37.5, -122.5, "2024-01-04T00:00:00"),
        ],
    )
    conn.commit()
    conn.close()

    # Monkeypatch DB_PATH in the tools module
    import tools.inventory_tools as inv
    monkeypatch.setattr(inv, "DB_PATH", str(db_file))
    return db_file


# ── search_inventory ──────────────────────────────────────────────────────────

def test_search_all_returns_results():
    from tools.inventory_tools import search_inventory
    result = json.loads(search_inventory())
    assert result["found"] == 4


def test_search_by_make():
    from tools.inventory_tools import search_inventory
    result = json.loads(search_inventory(make="Honda"))
    assert result["found"] == 1
    assert result["results"][0]["manufacturer"] == "Honda"


def test_search_by_max_price():
    from tools.inventory_tools import search_inventory
    result = json.loads(search_inventory(max_price=10000))
    assert result["found"] == 1
    assert result["results"][0]["price"] <= 10000


def test_search_by_color():
    from tools.inventory_tools import search_inventory
    result = json.loads(search_inventory(color="blue"))
    assert result["found"] == 1
    assert result["results"][0]["paint_color"] == "blue"


def test_search_by_fuel_electric():
    from tools.inventory_tools import search_inventory
    result = json.loads(search_inventory(fuel_type="electric"))
    assert result["found"] == 1
    assert result["results"][0]["model"] == "Model 3"


def test_search_no_results():
    from tools.inventory_tools import search_inventory
    result = json.loads(search_inventory(make="Lamborghini"))
    assert result["found"] == 0
    assert "No vehicles" in result["message"]


def test_search_combined_filters():
    from tools.inventory_tools import search_inventory
    result = json.loads(search_inventory(make="Honda", max_price=20000, color="blue"))
    assert result["found"] == 1


def test_search_state_filter():
    from tools.inventory_tools import search_inventory
    result = json.loads(search_inventory(state="TX"))
    assert result["found"] == 1
    assert result["results"][0]["state"] == "TX"


def test_search_year_range():
    from tools.inventory_tools import search_inventory
    result = json.loads(search_inventory(min_year=2020, max_year=2023))
    assert all(2020 <= r["year"] <= 2023 for r in result["results"])


# ── get_vehicle_details ───────────────────────────────────────────────────────

def test_get_vehicle_details_found():
    from tools.inventory_tools import get_vehicle_details
    result = json.loads(get_vehicle_details(vehicle_id=1))
    assert result["manufacturer"] == "Honda"


def test_get_vehicle_details_not_found():
    from tools.inventory_tools import get_vehicle_details
    result = json.loads(get_vehicle_details(vehicle_id=9999))
    assert "error" in result


# ── get_price_range ───────────────────────────────────────────────────────────

def test_get_price_range_all():
    from tools.inventory_tools import get_price_range
    result = json.loads(get_price_range())
    assert result["min_price"] == 8500
    assert result["max_price"] == 45000
    assert result["count"] == 4


def test_get_price_range_by_make():
    from tools.inventory_tools import get_price_range
    result = json.loads(get_price_range(make="Toyota"))
    assert result["count"] == 1
    assert result["min_price"] == 8500


# ── list_available_makes ──────────────────────────────────────────────────────

def test_list_available_makes():
    from tools.inventory_tools import list_available_makes
    result = json.loads(list_available_makes())
    makes = [m["make"] for m in result["makes"]]
    assert "Honda" in makes
    assert "Toyota" in makes
    assert result["total_makes"] == 4


# ── list_models_for_make ──────────────────────────────────────────────────────

def test_list_models_for_make():
    from tools.inventory_tools import list_models_for_make
    result = json.loads(list_models_for_make("Honda"))
    assert result["models"][0]["model"] == "Civic"


def test_list_models_for_make_not_found():
    from tools.inventory_tools import list_models_for_make
    result = json.loads(list_models_for_make("Bugatti"))
    assert "error" in result
