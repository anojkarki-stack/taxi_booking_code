from database import get_connection
from auth import hash_password

new_password = "Admin@123"
password_hash = hash_password(new_password)

connection = get_connection()
cursor = connection.cursor()

cursor.execute(
    """
    UPDATE users
    SET password_hash = %s
    WHERE email = %s AND role = 'admin'
    """,
    (password_hash, "admin@ridenow.com")
)

connection.commit()

print("Admin password updated:", cursor.rowcount)

cursor.close()
connection.close()