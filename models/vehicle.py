from models.base import BaseRepository
from utils.helpers import generate_id


class VehicleRepository(BaseRepository):
    TYPES = ("Bus", "Car", "Van")

    def add(self, vehicle_number, v_type, capacity):
        with self._db() as conn:
            try:
                cur = conn.cursor()
                if v_type not in self.TYPES:
                    return False, f"Type must be one of: {', '.join(self.TYPES)}"
                cur.execute(
                    "INSERT INTO vehicles (vehicle_id, vehicle_number, type, capacity) "
                    "VALUES (?, ?, ?, ?)",
                    (generate_id(), vehicle_number.strip().upper(), v_type, int(capacity))
                )
                conn.commit()
                return True, "Vehicle added."
            except Exception as e:
                return False, str(e)

    def get_all(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT vehicle_id, vehicle_number, type, capacity, status "
                "FROM vehicles ORDER BY vehicle_number"
            )
            return [dict(r) for r in cur.fetchall()]

    def get_active(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT vehicle_id, vehicle_number, type, capacity FROM vehicles "
                "WHERE status = 'Active' ORDER BY vehicle_number"
            )
            return [dict(r) for r in cur.fetchall()]

    def get_by_id(self, vehicle_id):
        return self._get_by_id("vehicles", "vehicle_id", vehicle_id)

    def update(self, vehicle_id, vehicle_number, v_type, capacity):
        with self._db() as conn:
            try:
                cur = conn.cursor()
                if v_type not in self.TYPES:
                    return False, f"Type must be one of: {', '.join(self.TYPES)}"
                cur.execute(
                    "UPDATE vehicles SET vehicle_number = ?, type = ?, capacity = ? "
                    "WHERE vehicle_id = ?",
                    (vehicle_number.strip().upper(), v_type, int(capacity), vehicle_id)
                )
                conn.commit()
                return True, "Vehicle updated."
            except Exception as e:
                return False, str(e)

    def set_status(self, vehicle_id, status):
        with self._db() as conn:
            try:
                cur = conn.cursor()
                if status == "Inactive":
                    cur.execute(
                        "SELECT COUNT(*) FROM trips "
                        "WHERE vehicle_id = ? AND status IN ('Scheduled', 'Running')",
                        (vehicle_id,)
                    )
                    if cur.fetchone()[0] > 0:
                        return False, "Cannot deactivate: vehicle has active or running trips."
                cur.execute(
                    "UPDATE vehicles SET status = ? WHERE vehicle_id = ?", (status, vehicle_id)
                )
                conn.commit()
                return True, f"Vehicle status set to {status}."
            except Exception as e:
                return False, str(e)


vehicle_model = VehicleRepository()
VEHICLE_TYPES = VehicleRepository.TYPES
