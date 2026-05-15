import hashlib
import uuid


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def generate_id() -> str:
    return str(uuid.uuid4())


def generate_ticket_number() -> str:
    from db.connection import get_connection
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM bookings")
    count = cur.fetchone()[0]
    conn.close()
    return f"TKT-{(count + 1):05d}"
