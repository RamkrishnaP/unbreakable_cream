"""
Sample Data Generator for Slurpp Sales Database
Generates realistic sales data for testing the agent.
"""

import sqlite3
import random
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
DB_FILE = "slurpp_sales.db"
NUM_WEEKS = 52  # One year of data
START_DATE = datetime(2024, 1, 1)

# Data dimensions
CHANNELS = ["Retail Store", "Online Delivery", "Kiosk/Cart"]
LOCATIONS = {
    "North": ["New Delhi", "Chandigarh", "Lucknow", "Jaipur"],
    "South": ["Bengaluru", "Chennai", "Hyderabad", "Kochi"],
    "East": ["Kolkata", "Bhubaneswar", "Patna", "Guwahati"],
    "West": ["Mumbai", "Pune", "Ahmedabad", "Surat"],
}


def create_database():
    """Create the database and schema."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Drop table if exists
    cursor.execute("DROP TABLE IF EXISTS weekly_sales")

    # Create table
    cursor.execute("""
        CREATE TABLE weekly_sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            week_start_date TEXT NOT NULL,
            channel TEXT NOT NULL,
            location TEXT NOT NULL,
            region TEXT NOT NULL,
            sales_units INTEGER NOT NULL
        )
    """)

    conn.commit()
    logger.info("Database and schema created")
    return conn


def generate_sales_data(conn):
    """Generate realistic sales data."""
    cursor = conn.cursor()
    records = []

    for week_num in range(NUM_WEEKS):
        week_start = START_DATE + timedelta(weeks=week_num)
        week_date_str = week_start.strftime("%Y-%m-%d")

        for region, cities in LOCATIONS.items():
            for location in cities:
                for channel in CHANNELS:
                    # Generate realistic sales with some patterns
                    base_sales = random.randint(100, 500)

                    # Add seasonal variation
                    seasonal_factor = 1 + 0.3 * random.random()
                    if week_num in range(40, 52):  # Holiday season
                        seasonal_factor *= 1.5

                    # Channel preferences
                    if channel == "Online Delivery":
                        channel_factor = 1.3
                    elif channel == "Retail Store":
                        channel_factor = 1.0
                    else:  # Kiosk/Cart
                        channel_factor = 0.7

                    # Regional differences
                    region_factors = {
                        "South": 1.2,
                        "North": 1.1,
                        "West": 1.0,
                        "East": 0.9,
                    }

                    sales_units = int(
                        base_sales
                        * seasonal_factor
                        * channel_factor
                        * region_factors[region]
                    )

                    records.append(
                        (week_date_str, channel, location, region, sales_units)
                    )

    # Insert all records
    cursor.executemany(
        "INSERT INTO weekly_sales (week_start_date, channel, location, region, sales_units) VALUES (?, ?, ?, ?, ?)",
        records,
    )

    conn.commit()
    logger.info(f"Generated {len(records)} sales records")


def verify_data(conn):
    """Verify the generated data."""
    cursor = conn.cursor()

    # Total records
    cursor.execute("SELECT COUNT(*) FROM weekly_sales")
    total = cursor.fetchone()[0]
    logger.info(f"Total records: {total}")

    # Sales by region
    cursor.execute(
        "SELECT region, SUM(sales_units) as total FROM weekly_sales GROUP BY region ORDER BY total DESC"
    )
    logger.info("Sales by region:")
    for row in cursor.fetchall():
        logger.info(f"  {row[0]}: {row[1]:,} units")

    # Sales by channel
    cursor.execute(
        "SELECT channel, SUM(sales_units) as total FROM weekly_sales GROUP BY channel ORDER BY total DESC"
    )
    logger.info("Sales by channel:")
    for row in cursor.fetchall():
        logger.info(f"  {row[0]}: {row[1]:,} units")

    # Date range
    cursor.execute(
        "SELECT MIN(week_start_date), MAX(week_start_date) FROM weekly_sales"
    )
    min_date, max_date = cursor.fetchone()
    logger.info(f"Date range: {min_date} to {max_date}")


def main():
    """Main function to generate sample data."""
    logger.info("Starting data generation...")

    try:
        conn = create_database()
        generate_sales_data(conn)
        verify_data(conn)
        conn.close()

        logger.info("✅ Data generation complete!")
        logger.info(f"Database saved to: {DB_FILE}")
        logger.info("\nYou can now run: python main.py")

    except Exception as e:
        logger.error(f"Error generating data: {e}", exc_info=True)


if __name__ == "__main__":
    main()
