"""
Autonomous Multi-Purpose Sales Agent — Entry Point
===================================================
Usage:
    python main.py          # Launch CLI chat interface
    python main.py --setup  # Generate sample dataset and exit
"""
import argparse
import os
import sys


def main():
    parser = argparse.ArgumentParser(
        description="Autonomous Multi-Purpose Vehicle Sales Agent"
    )
    parser.add_argument(
        "--setup",
        action="store_true",
        help="Generate the sample vehicle dataset (SQLite + CSV) and exit",
    )
    parser.add_argument(
        "--n",
        type=int,
        default=5000,
        help="Number of sample listings to generate (default: 5000)",
    )
    args = parser.parse_args()

    if args.setup:
        from scripts.generate_sample_data import main as generate
        generate(args.n)
        return

    # Check for database
    db_path = os.path.join(os.path.dirname(__file__), "data", "vehicles.db")
    if not os.path.exists(db_path):
        print("⚠️  Vehicle database not found.")
        print("   Run setup first:  python main.py --setup\n")
        sys.exit(1)

    # Launch CLI
    from interface.cli import run_cli
    run_cli()


if __name__ == "__main__":
    main()
