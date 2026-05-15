from db.connection import get_connection
from utils.helpers import generate_id


def add(source, destination, distance):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT route_id FROM routes WHERE LOWER(source) = ? AND LOWER(destination) = ?",
            (source.strip().lower(), destination.strip().lower())
        )
        if cur.fetchone():
            return False, "Route with same source and destination already exists."
        cur.execute(
            "INSERT INTO routes (route_id, source, destination, distance) VALUES (?, ?, ?, ?)",
            (generate_id(), source.strip(), destination.strip(), float(distance))
        )
        conn.commit()
        return True, "Route added."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def get_all():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT route_id, source, destination, distance, status FROM routes ORDER BY source")
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_active():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT route_id, source, destination, distance FROM routes WHERE status = 'Active' ORDER BY source"
        )
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_by_id(route_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM routes WHERE route_id = ?", (route_id,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update(route_id, source, destination, distance):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT route_id FROM routes WHERE LOWER(source) = ? AND LOWER(destination) = ? AND route_id != ?",
            (source.strip().lower(), destination.strip().lower(), route_id)
        )
        if cur.fetchone():
            return False, "Another route with the same source and destination exists."
        cur.execute(
            "UPDATE routes SET source = ?, destination = ?, distance = ? WHERE route_id = ?",
            (source.strip(), destination.strip(), float(distance), route_id)
        )
        conn.commit()
        return True, "Route updated."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()


def set_status(route_id, status):
    conn = get_connection()
    try:
        cur = conn.cursor()
        if status == "Inactive":
            cur.execute(
                """SELECT COUNT(*) FROM trips
                   WHERE route_id = ? AND status IN ('Scheduled', 'Running')""",
                (route_id,)
            )
            if cur.fetchone()[0] > 0:
                return False, "Cannot deactivate: route has active or running trips."
        cur.execute("UPDATE routes SET status = ? WHERE route_id = ?", (status, route_id))
        conn.commit()
        return True, f"Route status set to {status}."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()
