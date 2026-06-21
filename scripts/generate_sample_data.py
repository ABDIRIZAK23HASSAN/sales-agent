"""
Generate a realistic sample dataset mimicking the Craigslist Cars + Trucks dataset.
In production, replace this with the actual Kaggle dataset:
https://www.kaggle.com/datasets/austinreese/craigslist-carstrucks-data

Usage:
    python scripts/generate_sample_data.py
"""
import pandas as pd
import random
import sqlite3
import os
import sys

random.seed(42)

MAKES = {
    "Toyota": ["Camry", "Corolla", "RAV4", "Tacoma", "Prius", "Highlander", "4Runner"],
    "Honda": ["Civic", "Accord", "CR-V", "Pilot", "Fit", "Odyssey", "HR-V"],
    "Ford": ["F-150", "Mustang", "Explorer", "Escape", "Focus", "Edge", "Ranger"],
    "Chevrolet": ["Silverado", "Camaro", "Equinox", "Malibu", "Traverse", "Colorado"],
    "BMW": ["3 Series", "5 Series", "X3", "X5", "M3", "7 Series"],
    "Mercedes-Benz": ["C-Class", "E-Class", "GLE", "GLC", "A-Class", "S-Class"],
    "Nissan": ["Altima", "Sentra", "Rogue", "Pathfinder", "Frontier", "Maxima"],
    "Audi": ["A4", "A6", "Q5", "Q7", "A3", "Q3"],
    "Subaru": ["Outback", "Forester", "Impreza", "Legacy", "Crosstrek", "WRX"],
    "Jeep": ["Wrangler", "Cherokee", "Grand Cherokee", "Compass", "Renegade"],
    "Volkswagen": ["Jetta", "Passat", "Tiguan", "Golf", "Atlas", "ID.4"],
    "Hyundai": ["Elantra", "Sonata", "Tucson", "Santa Fe", "Kona", "Palisade"],
    "Kia": ["Optima", "Sorento", "Sportage", "Forte", "Telluride", "Soul"],
    "Ram": ["1500", "2500", "3500", "ProMaster"],
    "GMC": ["Sierra", "Terrain", "Acadia", "Canyon", "Yukon"],
}

COLORS = ["white", "black", "silver", "gray", "red", "blue", "green", "brown", "gold", "orange", "yellow", "purple"]
CONDITIONS = ["new", "like new", "excellent", "good", "fair", "salvage"]
FUEL_TYPES = ["gas", "diesel", "electric", "hybrid", "other"]
TRANSMISSIONS = ["automatic", "manual", "other"]
DRIVE_TYPES = ["fwd", "rwd", "4wd", "awd"]
TITLE_STATUSES = ["clean", "rebuilt", "salvage", "missing", "parts only", "lien"]
TYPES = ["sedan", "SUV", "pickup", "truck", "coupe", "hatchback", "wagon", "van", "minivan", "convertible", "offroad", "bus", "other"]
STATES = ["CA", "TX", "FL", "NY", "PA", "OH", "IL", "GA", "NC", "MI", "WA", "AZ", "CO", "TN", "OR"]


def generate_listing(listing_id):
    make = random.choice(list(MAKES.keys()))
    model = random.choice(MAKES[make])
    year = random.randint(2005, 2024)
    price = random.randint(1500, 85000)
    price = round(price / 100) * 100
    odometer = random.randint(0, 250000)
    color = random.choice(COLORS)
    condition = random.choice(CONDITIONS)
    fuel = random.choice(FUEL_TYPES)
    transmission = random.choice(TRANSMISSIONS)
    drive = random.choice(DRIVE_TYPES)
    title_status = random.choice(TITLE_STATUSES)
    car_type = random.choice(TYPES)
    state = random.choice(STATES)
    cylinders = random.choice(["4 cylinders", "6 cylinders", "8 cylinders", "other"])

    description = (
        f"{year} {make} {model} in {condition} condition. "
        f"{color.capitalize()} exterior. {odometer:,} miles. "
        f"{transmission.capitalize()} transmission. {fuel.capitalize()} powered."
    )

    return {
        "id": listing_id,
        "url": f"https://craigslist.org/cto/{listing_id}.html",
        "region": f"region_{random.randint(1, 50)}",
        "region_url": f"https://region{random.randint(1, 50)}.craigslist.org",
        "price": price,
        "year": year,
        "manufacturer": make,
        "model": model,
        "condition": condition,
        "cylinders": cylinders,
        "fuel": fuel,
        "odometer": odometer,
        "title_status": title_status,
        "transmission": transmission,
        "vin": f"VIN{random.randint(10000000, 99999999)}",
        "drive": drive,
        "size": random.choice(["compact", "full-size", "mid-size", "sub-compact"]),
        "type": car_type,
        "paint_color": color,
        "image_url": "",
        "description": description,
        "county": "",
        "state": state,
        "lat": round(random.uniform(25, 48), 6),
        "long": round(random.uniform(-122, -70), 6),
        "posting_date": (
            f"2024-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
            f"T{random.randint(0, 23):02d}:00:00-0700"
        ),
    }


def main(n=5000):
    print(f"Generating sample Craigslist Cars + Trucks dataset ({n} listings)...")
    listings = [generate_listing(7000000000 + i) for i in range(n)]
    df = pd.DataFrame(listings)

    os.makedirs("data", exist_ok=True)

    # Save CSV
    df.to_csv("data/vehicles.csv", index=False)
    print(f"✓ Saved data/vehicles.csv ({len(df)} rows)")

    # Save to SQLite
    conn = sqlite3.connect("data/vehicles.db")
    df.to_sql("vehicles", conn, if_exists="replace", index=False)
    conn.close()
    print("✓ Saved data/vehicles.db (SQLite database)")

    print("\nSample data:")
    print(df[["manufacturer", "model", "year", "price", "paint_color", "condition"]].head(5).to_string())
    print(f"\nMakes: {df['manufacturer'].nunique()} | Price range: ${df['price'].min():,} – ${df['price'].max():,}")


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    main(n)
