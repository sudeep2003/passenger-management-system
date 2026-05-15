from db.connection import get_connection
from utils.helpers import hash_password, generate_id


def register(full_name, phone, email, password, address):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO passengers (passenger_id, full_name, phone, email, password_hash, address)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (generate_id(), full_name.strip(), phone.strip(), email.strip().lower(),
             hash_password(password), address.strip())
        )
        conn.commit()
        return True, "Registration successful."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def login(email, password):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM passengers WHERE email = ? AND password_hash = ? AND status = 'Active'",
            (email.strip().lower(), hash_password(password))
        )
        row = cur.fetchone()
        return (True, dict(row)) if row else (False, "Invalid credentials or account inactive.")
    finally:
        conn.close()


def get_all():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT passenger_id, full_name, phone, email, address, status FROM passengers ORDER BY full_name")
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_by_id(passenger_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM passengers WHERE passenger_id = ?", (passenger_id,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update(passenger_id, full_name, phone, address):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE passengers SET full_name = ?, phone = ?, address = ? WHERE passenger_id = ?",
            (full_name.strip(), phone.strip(), address.strip(), passenger_id)
        )
        conn.commit()
        return True, "Passenger updated."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def set_status(passenger_id, status):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE passengers SET status = ? WHERE passenger_id = ?", (status, passenger_id))
        conn.commit()
        return True, f"Passenger status set to {status}."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def search(keyword):
    conn = get_connection()
    try:
        cur = conn.cursor()
        like = f"%{keyword}%"
        cur.execute(
            """SELECT passenger_id, full_name, phone, email, address, status
               FROM passengers WHERE full_name LIKE ? OR phone LIKE ? OR email LIKE ?""",
            (like, like, like)
        )
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()
