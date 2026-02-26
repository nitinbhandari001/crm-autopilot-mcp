"""Seed HubSpot with sample contacts and deals for development."""
import json
import argparse
from pathlib import Path


def seed_contacts(count: int = 20) -> None:
    """Create sample contacts in HubSpot.

    Args:
        count: Number of contacts to create.
    """
    raise NotImplementedError("TODO")


def seed_deals(count: int = 10) -> None:
    """Create sample deals linked to seeded contacts.

    Args:
        count: Number of deals to create.
    """
    raise NotImplementedError("TODO")


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Seed HubSpot with sample data")
    parser.add_argument("--contacts", type=int, default=20)
    parser.add_argument("--deals", type=int, default=10)
    args = parser.parse_args()

    print(f"Seeding {args.contacts} contacts and {args.deals} deals...")
    seed_contacts(args.contacts)
    seed_deals(args.deals)
    print("Done.")


if __name__ == "__main__":
    main()
