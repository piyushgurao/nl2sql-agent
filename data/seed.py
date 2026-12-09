
import random
import traceback
from datetime import date, timedelta

from faker import Faker
from sqlalchemy import create_engine, text

from core.config import settings


# ============================================================
# STEP 1: INITIALIZATION
# ============================================================

print("[DEBUG 1] seed.py file loaded successfully", flush=True)

random.seed(42)
Faker.seed(42)

fake = Faker()

print("[DEBUG 2] Faker and random initialized", flush=True)


# ============================================================
# STEP 2: DATABASE TABLE CREATION
# ============================================================

DDL = """
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS customers CASCADE;

CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    country VARCHAR(50),
    city VARCHAR(50),
    created_at DATE
);

CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    category VARCHAR(50),
    price NUMERIC(10, 2)
);

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    order_date DATE,
    status VARCHAR(30)
);

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER,
    unit_price NUMERIC(10, 2)
);
"""


# ============================================================
# STEP 3: SAMPLE DATA CONFIGURATION
# ============================================================

CATEGORIES = [
    "Electronics",
    "Books",
    "Clothing",
    "Home",
    "Sports",
    "Toys"
]

ADJECTIVES = [
    "Premium",
    "Smart",
    "Modern",
    "Classic",
    "Advanced",
    "Portable",
    "Eco-friendly"
]

PRODUCT_NOUNS = {
    "Electronics": ["Headphones", "Laptop", "Keyboard", "Mouse", "Speaker"],
    "Books": ["Novel", "Python Guide", "History Book", "Science Book"],
    "Clothing": ["T-Shirt", "Jacket", "Jeans", "Shoes"],
    "Home": ["Lamp", "Chair", "Table", "Cookware"],
    "Sports": ["Football", "Cricket Bat", "Yoga Mat", "Dumbbell"],
    "Toys": ["Puzzle", "Action Figure", "Board Game", "Toy Car"]
}

STATUS_WEIGHTS = {
    "completed": 7,
    "shipped": 2,
    "cancelled": 1,
    "pending": 1
}

COUNTRY_CITIES = {
    "India": ["Mumbai", "Pune", "Amravati", "Nagpur", "Delhi"],
    "USA": ["New York", "Chicago", "Boston", "Seattle"],
    "UK": ["London", "Manchester", "Birmingham"],
    "Canada": ["Toronto", "Vancouver", "Montreal"],
    "Australia": ["Sydney", "Melbourne", "Perth"]
}


# ============================================================
# STEP 4: MAIN FUNCTION
# ============================================================

def main():

    try:

        print("[DEBUG 3] Starting main() function", flush=True)

        # ----------------------------------------------------
        # DATABASE CONNECTION
        # ----------------------------------------------------

        print("[DEBUG 4] Checking admin database URL...", flush=True)

        if not settings.database_url_admin:
            raise ValueError("DATABASE_URL_ADMIN is missing in .env")

        print("[DEBUG 5] Admin database URL found", flush=True)

        print("[DEBUG 6] Creating SQLAlchemy engine...", flush=True)

        engine = create_engine(
            settings.database_url_admin,
            connect_args={"connect_timeout": 10}
        )

        print("[DEBUG 7] Engine created successfully", flush=True)

        # ----------------------------------------------------
        # TEST DATABASE CONNECTION
        # ----------------------------------------------------

        print("[DEBUG 8] Connecting to Neon database...", flush=True)

        with engine.connect() as conn:

            result = conn.execute(
                text("SELECT current_user, current_database()")
            )

            print(
                "[DEBUG 9] Database connection successful:",
                result.fetchone(),
                flush=True
            )

        # ----------------------------------------------------
        # START TRANSACTION
        # ----------------------------------------------------

        today = date.today()

        print("[DEBUG 10] Starting database transaction...", flush=True)

        with engine.begin() as conn:

            print("[DEBUG 11] Transaction started", flush=True)

            # ------------------------------------------------
            # CREATE TABLES
            # ------------------------------------------------

            print("[DEBUG 12] Dropping and creating tables...", flush=True)

            # Execute each SQL statement separately.
            for statement in DDL.split(";"):
                if statement.strip():
                    conn.execute(text(statement))

            print("[DEBUG 13] All tables created successfully", flush=True)

            # ------------------------------------------------
            # GENERATE CUSTOMERS
            # ------------------------------------------------

            print("[DEBUG 14] Generating 200 customers...", flush=True)

            customers = []

            for _ in range(200):

                country = random.choice(list(COUNTRY_CITIES.keys()))

                customers.append({
                    "name": fake.name(),
                    "email": fake.unique.email(),
                    "country": country,
                    "city": random.choice(COUNTRY_CITIES[country]),
                    "created_at": today - timedelta(
                        days=random.randint(30, 1000)
                    )
                })

            conn.execute(
                text("""
                    INSERT INTO customers
                    (name, email, country, city, created_at)
                    VALUES
                    (:name, :email, :country, :city, :created_at)
                """),
                customers
            )

            print("[DEBUG 15] 200 customers inserted", flush=True)

            # ------------------------------------------------
            # GENERATE PRODUCTS
            # ------------------------------------------------

            print("[DEBUG 16] Generating 40 products...", flush=True)

            products = []

            for _ in range(40):

                category = random.choice(CATEGORIES)

                product_name = (
                    random.choice(ADJECTIVES)
                    + " "
                    + random.choice(PRODUCT_NOUNS[category])
                )

                products.append({
                    "name": product_name,
                    "category": category,
                    "price": round(random.uniform(100, 50000), 2)
                })

            conn.execute(
                text("""
                    INSERT INTO products
                    (name, category, price)
                    VALUES
                    (:name, :category, :price)
                """),
                products
            )

            print("[DEBUG 17] 40 products inserted", flush=True)

            # ------------------------------------------------
            # GENERATE ORDERS AND ORDER ITEMS
            # ------------------------------------------------

            print("[DEBUG 18] Generating 1500 orders...", flush=True)

            orders = []
            order_items = []

            for order_id in range(1, 1501):

                orders.append({
                    "customer_id": random.randint(1, 200),
                    "order_date": today - timedelta(
                        days=random.randint(0, 730)
                    ),
                    "status": random.choices(
                        list(STATUS_WEIGHTS.keys()),
                        weights=list(STATUS_WEIGHTS.values()),
                        k=1
                    )[0]
                })

                number_of_items = random.randint(1, 4)

                for _ in range(number_of_items):

                    product_id = random.randint(1, 40)

                    order_items.append({
                        "order_id": order_id,
                        "product_id": product_id,
                        "quantity": random.randint(1, 5),
                        "unit_price": products[product_id - 1]["price"]
                    })

                if order_id % 500 == 0:
                    print(
                        f"[DEBUG] Generated {order_id} orders...",
                        flush=True
                    )

            print(
                f"[DEBUG 19] Generated {len(orders)} orders "
                f"and {len(order_items)} order items",
                flush=True
            )

            # ------------------------------------------------
            # INSERT ORDERS
            # ------------------------------------------------

            print("[DEBUG 20] Inserting orders...", flush=True)

            conn.execute(
                text("""
                    INSERT INTO orders
                    (customer_id, order_date, status)
                    VALUES
                    (:customer_id, :order_date, :status)
                """),
                orders
            )

            print("[DEBUG 21] 1500 orders inserted", flush=True)

            # ------------------------------------------------
            # INSERT ORDER ITEMS
            # ------------------------------------------------

            print("[DEBUG 22] Inserting order items...", flush=True)

            conn.execute(
                text("""
                    INSERT INTO order_items
                    (order_id, product_id, quantity, unit_price)
                    VALUES
                    (:order_id, :product_id, :quantity, :unit_price)
                """),
                order_items
            )

            print("[DEBUG 23] Order items inserted", flush=True)

            # ------------------------------------------------
            # VERIFY RECORD COUNTS
            # ------------------------------------------------

            print("[DEBUG 24] Verifying inserted records...", flush=True)

            for table in ["customers", "products", "orders", "order_items"]:

                count = conn.execute(
                    text(f"SELECT COUNT(*) FROM {table}")
                ).scalar_one()

                print(f"[DEBUG] {table}: {count} records", flush=True)

        # ----------------------------------------------------
        # TRANSACTION COMPLETED
        # ----------------------------------------------------

        print("\n[SUCCESS] Database transaction committed!", flush=True)
        print("[SUCCESS] Sample data seeded successfully!", flush=True)

        engine.dispose()

    except Exception as e:

        print("\n[ERROR] An error occurred!", flush=True)
        print(f"[ERROR TYPE] {type(e).__name__}", flush=True)
        print(f"[ERROR MESSAGE] {e}", flush=True)

        print("\n[TRACEBACK] Full error details:", flush=True)

        traceback.print_exc()

        raise


# ============================================================
# STEP 5: EXECUTION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    print("[DEBUG 0] Python execution started", flush=True)

    main()
