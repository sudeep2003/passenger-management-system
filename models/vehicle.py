from db.connection import get_connection
from utils.helpers import generate_id

VEHICLE_TYPES = ("Bus", "Car", "Van")


def add(vehicle_number, v_type, capacity):
    conn = get_connection()
    try:
        cur = conn.cursor()
        if v_type not in VEHICLE_TYPES:
            return False, f"Type must be one of: {', '.join(VEHICLE_TYPES)}"
        cur.execute(
            "INSERT INTO vehicles (vehicle_id, vehicle_number, type, capacity) VALUES (?, ?, ?, ?)",
            (generate_id(), vehicle_number.strip().upper(), v_type, int(capacity))
        )
        conn.commit()
        return True, "Vehicle added."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_all():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT vehicle_id, vehicle_number, type, capacity, status FROM vehicles ORDER BY vehicle_number")
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_active():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT vehicle_id, vehicle_number, type, capacity FROM vehicles WHERE status = 'Active' ORDER BY vehicle_number"
        )
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_by_id(vehicle_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM vehicles WHERE vehicle_id = ?", (vehicle_id,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update(vehicle_id, vehicle_number, v_type, capacity):
    conn = get_connection()
    try:
        cur = conn.cursor()
        if v_type not in VEHICLE_TYPES:
            return False, f"Type must be one of: {', '.join(VEHICLE_TYPES)}"
        cur.execute(
            "UPDATE vehicles SET vehicle_number = ?, type = ?, capacity = ? WHERE vehicle_id = ?",
            (vehicle_number.strip().upper(), v_type, int(capacity), vehicle_id)
        )
        conn.commit()
        return True, "Vehicle updated."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def set_status(vehicle_id, status):
    conn = get_connection()
    try:
        cur = conn.cursor()
        if status == "Inactive":
            cur.execute(
                """SELECT COUNT(*) FROM trips
                   WHERE vehicle_id = ? AND status IN ('Scheduled', 'Running')""",
                (vehicle_id,)
            )
            if cur.fetchone()[0] > 0:
                return False, "Cannot deactivate: vehicle has active or running trips."
        cur.execute("UPDATE vehicles SET status = ? WHERE vehicle_id = ?", (status, vehicle_id))
        conn.commit()
        return True, f"Vehicle status set to {status}."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()
