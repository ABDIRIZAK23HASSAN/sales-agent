"""
Inventory Tools — Custom Python functions that query the vehicle inventory.
These are the "tools" given to the LLM agent so it can retrieve real-time data
instead of relying on pre-trained knowledge.
"""
import sqlite3
import json
import os
from typing import Optional

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "vehicles.db")


def _get_connection():
    """Return a SQLite connection to the vehicles database."""
    db_path = os.path.abspath(DB_PATH)
    if not os.path.exists(db_path):
        raise FileNotFoundError(
            f"Database not found at {db_path}. "
            "Run `python scripts/generate_sample_data.py` first."
        )
    return sqlite3.connect(db_path)


def search_inventory(
    make: Optional[str] = None,
    model: Optional[str] = None,
    max_price: Optional[float] = None,
    min_price: Optional[float] = None,
    color: Optional[str] = None,
    year: Optional[int] = None,
    min_year: Optional[int] = None,
    max_year: Optional[int] = None,
    condition: Optional[str] = None,
    fuel_type: Optional[str] = None,
    transmission: Optional[str] = None,
    drive: Optional[str] = None,
    vehicle_type: Optional[str] = None,
    state: Optional[str] = None,
    max_odometer: Optional[int] = None,
    limit: int = 10,
) -> str:
    """
    Search the vehicle inventory with flexible filters.

    Args:
        make:           Manufacturer (e.g. "Honda", "Toyota")
        model:          Model name (e.g. "Civic", "Camry")
        max_price:      Maximum listing price in USD
        min_price:      Minimum listing price in USD
        color:          Exterior paint color (e.g. "blue", "red")
        year:           Exact model year (e.g. 2020)
        min_year:       Minimum model year
        max_year:       Maximum model year
        condition:      Vehicle condition ("new", "like new", "excellent", "good", "fair")
        fuel_type:      Fuel type ("gas", "diesel", "electric", "hybrid")
        transmission:   "automatic" or "manual"
        drive:          Drive type ("fwd", "rwd", "4wd", "awd")
        vehicle_type:   Body type ("sedan", "SUV", "pickup", "truck", "coupe", ...)
        state:          US state abbreviation (e.g. "CA", "TX")
        max_odometer:   Maximum odometer reading in miles
        limit:          Maximum number of results to return (default 10)

    Returns:
        JSON string with a list of matching vehicles or an error message.
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor()

        query = "SELECT id, manufacturer, model, year, price, paint_color, condition, fuel, transmission, drive, type, odometer, state, title_status, description FROM vehicles WHERE 1=1"
        params = []

        if make:
            query += " AND LOWER(manufacturer) LIKE LOWER(?)"
            params.append(f"%{make}%")
        if model:
            query += " AND LOWER(model) LIKE LOWER(?)"
            params.append(f"%{model}%")
        if max_price is not None:
            query += " AND price <= ?"
            params.append(max_price)
        if min_price is not None:
            query += " AND price >= ?"
            params.append(min_price)
        if color:
            query += " AND LOWER(paint_color) LIKE LOWER(?)"
            params.append(f"%{color}%")
        if year:
            query += " AND year = ?"
            params.append(year)
        if min_year:
            query += " AND year >= ?"
            params.append(min_year)
        if max_year:
            query += " AND year <= ?"
            params.append(max_year)
        if condition:
            query += " AND LOWER(condition) LIKE LOWER(?)"
            params.append(f"%{condition}%")
        if fuel_type:
            query += " AND LOWER(fuel) LIKE LOWER(?)"
            params.append(f"%{fuel_type}%")
        if transmission:
            query += " AND LOWER(transmission) LIKE LOWER(?)"
            params.append(f"%{transmission}%")
        if drive:
            query += " AND LOWER(drive) LIKE LOWER(?)"
            params.append(f"%{drive}%")
        if vehicle_type:
            query += " AND LOWER(type) LIKE LOWER(?)"
            params.append(f"%{vehicle_type}%")
        if state:
            query += " AND UPPER(state) = UPPER(?)"
            params.append(state)
        if max_odometer is not None:
            query += " AND odometer <= ?"
            params.append(max_odometer)

        query += " ORDER BY price ASC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return json.dumps({"found": 0, "results": [], "message": "No vehicles matched your search criteria."})

        columns = ["id", "manufacturer", "model", "year", "price", "paint_color",
                   "condition", "fuel", "transmission", "drive", "type",
                   "odometer", "state", "title_status", "description"]
        results = [dict(zip(columns, row)) for row in rows]

        return json.dumps({"found": len(results), "results": results})

    except Exception as e:
        return json.dumps({"error": str(e)})


def get_vehicle_details(vehicle_id: int) -> str:
    """
    Retrieve full details for a specific vehicle by its listing ID.

    Args:
        vehicle_id: The unique listing ID of the vehicle.

    Returns:
        JSON string with complete vehicle details or an error message.
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vehicles WHERE id = ?", (vehicle_id,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            return json.dumps({"error": f"No vehicle found with ID {vehicle_id}."})

        columns = [desc[0] for desc in cursor.description]
        # cursor.description is None after conn.close(); re-query for columns
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(vehicles)")
        columns = [r[1] for r in cursor.fetchall()]
        conn.close()

        conn2 = _get_connection()
        cur2 = conn2.cursor()
        cur2.execute("SELECT * FROM vehicles WHERE id = ?", (vehicle_id,))
        row2 = cur2.fetchone()
        conn2.close()

        return json.dumps(dict(zip(columns, row2)))

    except Exception as e:
        return json.dumps({"error": str(e)})


def get_price_range(
    make: Optional[str] = None,
    model: Optional[str] = None,
    year: Optional[int] = None,
) -> str:
    """
    Get price statistics for a given make/model/year combination.

    Args:
        make:  Manufacturer name
        model: Model name
        year:  Model year

    Returns:
        JSON string with min, max, and average price.
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor()

        query = "SELECT MIN(price), MAX(price), AVG(price), COUNT(*) FROM vehicles WHERE price > 0"
        params = []

        if make:
            query += " AND LOWER(manufacturer) LIKE LOWER(?)"
            params.append(f"%{make}%")
        if model:
            query += " AND LOWER(model) LIKE LOWER(?)"
            params.append(f"%{model}%")
        if year:
            query += " AND year = ?"
            params.append(year)

        cursor.execute(query, params)
        row = cursor.fetchone()
        conn.close()

        if not row or row[3] == 0:
            return json.dumps({"error": "No matching vehicles found for price range query."})

        return json.dumps({
            "min_price": row[0],
            "max_price": row[1],
            "avg_price": round(row[2], 2),
            "count": row[3],
        })

    except Exception as e:
        return json.dumps({"error": str(e)})


def list_available_makes() -> str:
    """
    Return all vehicle manufacturers currently in the inventory.

    Returns:
        JSON string with a sorted list of manufacturer names and their counts.
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT manufacturer, COUNT(*) as count FROM vehicles GROUP BY manufacturer ORDER BY count DESC"
        )
        rows = cursor.fetchall()
        conn.close()
        result = [{"make": r[0], "count": r[1]} for r in rows]
        return json.dumps({"makes": result, "total_makes": len(result)})
    except Exception as e:
        return json.dumps({"error": str(e)})


def list_models_for_make(make: str) -> str:
    """
    Return all models available for a given manufacturer.

    Args:
        make: Manufacturer name (e.g. "Honda")

    Returns:
        JSON string with a list of model names and their counts.
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT model, COUNT(*) as count FROM vehicles WHERE LOWER(manufacturer) LIKE LOWER(?) GROUP BY model ORDER BY count DESC",
            (f"%{make}%",),
        )
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return json.dumps({"error": f"No models found for manufacturer '{make}'."})

        result = [{"model": r[0], "count": r[1]} for r in rows]
        return json.dumps({"make": make, "models": result})
    except Exception as e:
        return json.dumps({"error": str(e)})


# ── OpenAI function-calling schemas ──────────────────────────────────────────

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_inventory",
            "description": (
                "Search the live vehicle inventory with optional filters. "
                "Use this whenever the customer asks about available cars, trucks, or vehicles."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "make":         {"type": "string",  "description": "Manufacturer name, e.g. 'Honda'"},
                    "model":        {"type": "string",  "description": "Model name, e.g. 'Civic'"},
                    "max_price":    {"type": "number",  "description": "Maximum price in USD"},
                    "min_price":    {"type": "number",  "description": "Minimum price in USD"},
                    "color":        {"type": "string",  "description": "Paint color, e.g. 'blue'"},
                    "year":         {"type": "integer", "description": "Exact model year"},
                    "min_year":     {"type": "integer", "description": "Minimum model year"},
                    "max_year":     {"type": "integer", "description": "Maximum model year"},
                    "condition":    {"type": "string",  "description": "Condition: new, like new, excellent, good, fair"},
                    "fuel_type":    {"type": "string",  "description": "Fuel type: gas, diesel, electric, hybrid"},
                    "transmission": {"type": "string",  "description": "automatic or manual"},
                    "drive":        {"type": "string",  "description": "fwd, rwd, 4wd, or awd"},
                    "vehicle_type": {"type": "string",  "description": "Body type: sedan, SUV, pickup, truck, coupe, etc."},
                    "state":        {"type": "string",  "description": "US state abbreviation, e.g. 'CA'"},
                    "max_odometer": {"type": "integer", "description": "Maximum odometer reading in miles"},
                    "limit":        {"type": "integer", "description": "Max results to return (default 10)"},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_vehicle_details",
            "description": "Get full details for a specific vehicle by its listing ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "vehicle_id": {"type": "integer", "description": "The unique listing ID of the vehicle"},
                },
                "required": ["vehicle_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_price_range",
            "description": "Get minimum, maximum, and average price for a make/model/year combination.",
            "parameters": {
                "type": "object",
                "properties": {
                    "make":  {"type": "string",  "description": "Manufacturer name"},
                    "model": {"type": "string",  "description": "Model name"},
                    "year":  {"type": "integer", "description": "Model year"},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_available_makes",
            "description": "List all manufacturers currently available in the inventory.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_models_for_make",
            "description": "List all models available for a specific manufacturer.",
            "parameters": {
                "type": "object",
                "properties": {
                    "make": {"type": "string", "description": "Manufacturer name"},
                },
                "required": ["make"],
            },
        },
    },
]

# Map function names to their Python implementations
TOOL_FUNCTIONS = {
    "search_inventory":    search_inventory,
    "get_vehicle_details": get_vehicle_details,
    "get_price_range":     get_price_range,
    "list_available_makes": list_available_makes,
    "list_models_for_make": list_models_for_make,
}
