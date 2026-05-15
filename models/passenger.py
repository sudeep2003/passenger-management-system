from models.base import BaseRepository
from utils.helpers import hash_password, generate_id


class PassengerRepository(BaseRepository):
    def register(self, full_name, phone, email, password, address):
        with self._db() as conn:
            try:
                cur = conn.cursor()
                cur.execute(
                    """INSERT INTO passengers
                           (passenger_id, full_name, phone, email, password_hash, address)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (generate_id(), full_name.strip(), phone.strip(),
                     email.strip().lower(), hash_password(password), address.strip())
                )
                conn.commit()
                return True, "Registration successful."
            except Exception as e:
                return False, str(e)

    def login(self, email, password):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT * FROM passengers WHERE email = ? AND password_hash = ? AND status = 'Active'",
                (email.strip().lower(), hash_password(password))
            )
            row = cur.fetchone()
            return (True, dict(row)) if row else (False, "Invalid credentials or account inactive.")

    def get_all(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT passenger_id, full_name, phone, email, address, status "
                "FROM passengers ORDER BY full_name"
            )
            return [dict(r) for r in cur.fetchall()]

    def get_by_id(self, passenger_id):
        return self._get_by_id("passengers", "passenger_id", passenger_id)

    def update(self, passenger_id, full_name, phone, address):
        with self._db() as conn:
            try:
                cur = conn.cursor()
                cur.execute(
                    "UPDATE passengers SET full_name = ?, phone = ?, address = ? "
                    "WHERE passenger_id = ?",
                    (full_name.strip(), phone.strip(), address.strip(), passenger_id)
                )
                conn.commit()
                return True, "Passenger updated."
            except Exception as e:
                return False, str(e)

    def set_status(self, passenger_id, status):
        return self._set_status("passengers", "passenger_id", passenger_id, status, "Passenger")

    def search(self, keyword):
        with self._db() as conn:
            cur = conn.cursor()
            like = f"%{keyword}%"
            cur.execute(
                """SELECT passenger_id, full_name, phone, email, address, status
                   FROM passengers WHERE full_name LIKE ? OR phone LIKE ? OR email LIKE ?""",
                (like, like, like)
            )
            return [dict(r) for r in cur.fetchall()]


passenger_model = PassengerRepository()
