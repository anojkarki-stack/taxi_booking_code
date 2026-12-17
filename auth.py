
import hashlib
import hmac
import os
from database import run_query


def hash_password(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        120000
    )
    return salt.hex() + ":" + digest.hex()


def verify_password(password, stored):
    try:
        salt_text, digest_text = stored.split(":", 1)
        salt = bytes.fromhex(salt_text)
        expected = bytes.fromhex(digest_text)

        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            120000
        )

        return hmac.compare_digest(actual, expected)

    except (ValueError, AttributeError):
        return False


def register_user(
    name,
    email,
    phone,
    password,
    role,
    vehicle_type=None,
    vehicle_number=None
):
    name = name.strip()
    email = email.strip().lower()
    phone = phone.strip()

    if not all((name, email, phone, password)):
        return False, "Please complete all required fields."

    if role not in ("customer", "driver"):
        return False, "Select a valid account type."

    if len(password) < 6:
        return False, "Password must contain at least 6 characters."

    if role == "driver" and not all((vehicle_type, vehicle_number)):
        return False, "Enter vehicle type and vehicle number."

    existing = run_query(
        "SELECT id FROM users WHERE email=%s",
        (email,),
        fetch=True,
        one=True
    )

    if existing:
        return False, "This email is already registered."

    password_hash = hash_password(password)

    if role == "driver":
        run_query(
            """INSERT INTO users
            (full_name, email, phone, password_hash, role,
            vehicle_type, vehicle_number, driver_status)
            VALUES (%s, %s, %s, %s, 'driver', %s, %s, 'pending')""",
            (
                name,
                email,
                phone,
                password_hash,
                vehicle_type,
                vehicle_number
            )
        )

    else:
        run_query(
            """INSERT INTO users
            (full_name, email, phone, password_hash, role)
            VALUES (%s, %s, %s, %s, 'customer')""",
            (
                name,
                email,
                phone,
                password_hash
            )
        )

    return True, "Account created successfully. Drivers must wait for admin approval."


def login_user(email, password):
    columns = [
        "id",
        "full_name",
        "email",
        "phone",
        "password_hash",
        "role",
        "vehicle_type",
        "vehicle_number",
        "driver_status",
        "created_at"
    ]

    row = run_query(
        """SELECT id, full_name, email, phone, password_hash,
        role, vehicle_type, vehicle_number, driver_status, created_at
        FROM users WHERE email=%s""",
        (email.strip().lower(),),
        fetch=True,
        one=True
    )

    if not row:
        return None, "Incorrect email or password."

    if isinstance(row, dict):
        user = row
    else:
        user = dict(zip(columns, row))

    if not verify_password(password, user["password_hash"]):
        return None, "Incorrect email or password."

    if user["role"] == "driver" and user["driver_status"] != "approved":
        return None, "Your driver account is pending approval or blocked."

    return user, "Login successful."
