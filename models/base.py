from contextlib import contextmanager
from db.connection import get_connection


class BaseRepository:
    @contextmanager
    def _db(self):
        conn = get_connection()
        try:
            yield conn
        finally:
            conn.close()

    def _get_by_id(self, table, id_col, id_val):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute(f"SELECT * FROM {table} WHERE {id_col} = ?", (id_val,))
            row = cur.fetchone()
            return dict(row) if row else None

    def _set_status(self, table, id_col, id_val, status, entity_name):
        with self._db() as conn:
            try:
                cur = conn.cursor()
                cur.execute(
                    f"UPDATE {table} SET status = ? WHERE {id_col} = ?",
                    (status, id_val)
                )
                conn.commit()
                return True, f"{entity_name} status set to {status}."
            except Exception as e:
                return False, str(e)
