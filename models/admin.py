from models.base import BaseRepository
from utils.helpers import hash_password


class AdminRepository(BaseRepository):
    def login(self, username, password):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT * FROM admins WHERE username = ? AND password_hash = ?",
                (username, hash_password(password))
            )
            row = cur.fetchone()
            return dict(row) if row else None


admin_model = AdminRepository()
