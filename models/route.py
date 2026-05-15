from models.base import BaseRepository
from utils.helpers import generate_id


class RouteRepository(BaseRepository):
    def add(self, source, destination, distance):
        with self._db() as conn:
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

    def get_all(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT route_id, source, destination, distance, status FROM routes ORDER BY source"
            )
            return [dict(r) for r in cur.fetchall()]

    def get_active(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT route_id, source, destination, distance FROM routes "
                "WHERE status = 'Active' ORDER BY source"
            )
            return [dict(r) for r in cur.fetchall()]

    def get_by_id(self, route_id):
        return self._get_by_id("routes", "route_id", route_id)

    def update(self, route_id, source, destination, distance):
        with self._db() as conn:
            try:
                cur = conn.cursor()
                cur.execute(
                    "SELECT route_id FROM routes "
                    "WHERE LOWER(source) = ? AND LOWER(destination) = ? AND route_id != ?",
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

    def set_status(self, route_id, status):
        with self._db() as conn:
            try:
                cur = conn.cursor()
                if status == "Inactive":
                    cur.execute(
                        "SELECT COUNT(*) FROM trips "
                        "WHERE route_id = ? AND status IN ('Scheduled', 'Running')",
                        (route_id,)
                    )
                    if cur.fetchone()[0] > 0:
                        return False, "Cannot deactivate: route has active or running trips."
                cur.execute(
                    "UPDATE routes SET status = ? WHERE route_id = ?", (status, route_id)
                )
                conn.commit()
                return True, f"Route status set to {status}."
            except Exception as e:
                return False, str(e)


route_model = RouteRepository()
