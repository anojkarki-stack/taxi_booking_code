
import mysql.connector
from config import DB_USER, DB_PASSWORD, DB_NAME

DB_HOST = "localhost"


def server_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        connection_timeout=10,
        use_pure=True
    )


def get_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        connection_timeout=10,
        use_pure=True
    )


def initialize_database():

    print("Step 1: Connecting to MySQL...", flush=True)

    conn = server_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`"
        )
    finally:
        cursor.close()
        conn.close()

    print("Step 2: Database created or checked.", flush=True)

    conn = get_connection()
    cursor = conn.cursor()

    try:
        print("Step 3: Creating users table...", flush=True)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(120) UNIQUE NOT NULL,
                phone VARCHAR(25) NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                role ENUM('customer','driver','admin') NOT NULL,
                vehicle_type VARCHAR(50),
                vehicle_number VARCHAR(30),
                driver_status ENUM(
                    'pending','approved','blocked'
                ) DEFAULT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        print("Step 4: Creating bookings table...", flush=True)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                customer_id INT NOT NULL,
                driver_id INT NULL,
                pickup VARCHAR(255) NOT NULL,
                destination VARCHAR(255) NOT NULL,
                ride_date DATETIME NOT NULL,
                vehicle_type VARCHAR(50) NOT NULL,
                passengers INT NOT NULL,
                fare DECIMAL(10,2) NOT NULL,

                status ENUM(
                    'pending',
                    'accepted',
                    'rejected',
                    'ongoing',
                    'completed',
                    'cancelled'
                ) DEFAULT 'pending',

                payment_method VARCHAR(20) NOT NULL DEFAULT 'Cash',
                payment_status VARCHAR(20) NOT NULL DEFAULT 'unpaid',

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (customer_id) REFERENCES users(id),
                FOREIGN KEY (driver_id) REFERENCES users(id)
            )
        """)

        print("Step 5: Checking payment columns...", flush=True)

        payment_columns = {
            "payment_method": "VARCHAR(20) NOT NULL DEFAULT 'Cash'",
            "payment_status": "VARCHAR(20) NOT NULL DEFAULT 'unpaid'"
        }

        cursor.execute("SHOW COLUMNS FROM bookings")
        existing_columns = [
            column[0] for column in cursor.fetchall()
        ]

        for column_name, column_type in payment_columns.items():
            if column_name not in existing_columns:
                cursor.execute(
                    f"ALTER TABLE bookings ADD COLUMN "
                    f"{column_name} {column_type}"
                )

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS payments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                booking_id INT NOT NULL,
                customer_id INT NOT NULL,
                method VARCHAR(20) NOT NULL,
                amount DECIMAL(10,2) NOT NULL,
                status VARCHAR(20) NOT NULL,
                reference VARCHAR(40) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (booking_id) REFERENCES bookings(id),
                FOREIGN KEY (customer_id) REFERENCES users(id)
            )
        """)

        conn.commit()

        print("Step 6: Checking administrator account...", flush=True)

        from auth import hash_password

        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            ("admin@ridenow.com",)
        )

        if cursor.fetchone() is None:
            cursor.execute("""
                INSERT INTO users (
                    full_name,
                    email,
                    phone,
                    password_hash,
                    role
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                "System Administrator",
                "admin@ridenow.com",
                "9800000000",
                hash_password("Admin@123"),
                "admin"
            ))

        conn.commit()

        print("Step 7: Database initialization completed!", flush=True)

    finally:
        cursor.close()
        conn.close()


def run_query(query, values=(), fetch=False, one=False):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(query, values)

        if fetch:
            if one:
                result = cursor.fetchone()
            else:
                result = cursor.fetchall()
        else:
            conn.commit()
            result = cursor.lastrowid

        return result

    finally:
        cursor.close()
        conn.close()
