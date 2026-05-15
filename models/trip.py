from datetime import datetime
from models.base import BaseRepository
from utils.helpers import generate_id


class TripRepository(BaseRepository):
    VALID_STATUSES = ("Scheduled", "Running", "Completed", "Cancelled")

    def add(self, route_id, vehicle_id, departure_time, arrival_time, fare):
        with self._db() as conn:
            try:
                dep = datetime.fromisoformat(departure_time)
                arr = datetime.fromisoformat(arrival_time)
                if arr <= dep:
                    return False, "Arrival time must be after departure time."

                cur = conn.cursor()
                cur.execute(
                    "SELECT capacity FROM vehicles WHERE vehicle_id = ? AND status = 'Active'",
                    (vehicle_id,)
                )
                row = cur.fetchone()
                if not row:
                    return False, "Vehicle not found or inactive."
                capacity = row["capacity"]

                cur.execute(
                    "SELECT route_id FROM routes WHERE route_id = ? AND status = 'Active'",
                    (route_id,)
                )
                if not cur.fetchone():
                    return False, "Route not found or inactive."

                cur.execute(
                    """INSERT INTO trips
                           (trip_id, route_id, vehicle_id, departure_time,
                            arrival_time, fare, seats_available)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (generate_id(), route_id, vehicle_id,
                     departure_time, arrival_time, float(fare), capacity)
                )
                conn.commit()
                return True, "Trip added."
            except Exception as e:
                return False, str(e)

    def get_all(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT t.trip_id, r.source, r.destination, v.vehicle_number,
                       t.departure_time, t.arrival_time, t.fare, t.seats_available, t.status
                FROM trips t
                JOIN routes r ON t.route_id = r.route_id
                JOIN vehicles v ON t.vehicle_id = v.vehicle_id
                ORDER BY t.departure_time
            """)
            return [dict(r) for r in cur.fetchall()]

    def get_available(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT t.trip_id, r.source, r.destination, v.vehicle_number, v.type,
                       t.departure_time, t.arrival_time, t.fare, t.seats_available
                FROM trips t
                JOIN routes r ON t.route_id = r.route_id
                JOIN vehicles v ON t.vehicle_id = v.vehicle_id
                WHERE t.status = 'Scheduled' AND t.seats_available > 0
                ORDER BY t.departure_time
            """)
            return [dict(r) for r in cur.fetchall()]

    def get_by_id(self, trip_id):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT t.*, r.source, r.destination, v.vehicle_number, v.capacity
                FROM trips t
                JOIN routes r ON t.route_id = r.route_id
                JOIN vehicles v ON t.vehicle_id = v.vehicle_id
                WHERE t.trip_id = ?
            """, (trip_id,))
            row = cur.fetchone()
            return dict(row) if row else None

    def update_status(self, trip_id, status):
        if status not in self.VALID_STATUSES:
            return False, f"Invalid status. Must be one of: {', '.join(self.VALID_STATUSES)}"
        with self._db() as conn:
            try:
                cur = conn.cursor()
                cur.execute("SELECT status FROM trips WHERE trip_id = ?", (trip_id,))
                if not cur.fetchone():
                    return False, "Trip not found."
                cur.execute(
                    "UPDATE trips SET status = ? WHERE trip_id = ?", (status, trip_id)
                )
                conn.commit()
                return True, f"Trip status updated to {status}."
            except Exception as e:
                return False, str(e)

    def update(self, trip_id, departure_time, arrival_time, fare):
        with self._db() as conn:
            try:
                dep = datetime.fromisoformat(departure_time)
                arr = datetime.fromisoformat(arrival_time)
                if arr <= dep:
                    return False, "Arrival time must be after departure time."
                cur = conn.cursor()
                cur.execute(
                    "UPDATE trips SET departure_time = ?, arrival_time = ?, fare = ? "
                    "WHERE trip_id = ?",
                    (departure_time, arrival_time, float(fare), trip_id)
                )
                conn.commit()
                return True, "Trip updated."
            except Exception as e:
                return False, str(e)


trip_model = TripRepository()
VALID_STATUSES = TripRepository.VALID_STATUSES
