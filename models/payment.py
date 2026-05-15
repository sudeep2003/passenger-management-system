from datetime import datetime
from models.base import BaseRepository


class PaymentRepository(BaseRepository):
    MODES = ("Cash", "Card", "UPI")

    def pay(self, booking_id, mode):
        if mode not in self.MODES:
            return False, f"Mode must be one of: {', '.join(self.MODES)}"
        with self._db() as conn:
            try:
                cur = conn.cursor()
                cur.execute(
                    "SELECT * FROM payments WHERE booking_id = ? AND status = 'Pending'",
                    (booking_id,)
                )
                payment = cur.fetchone()
                if not payment:
                    return False, "No pending payment found for this booking."

                paid_at = datetime.now().isoformat()
                cur.execute(
                    "UPDATE payments SET mode = ?, status = 'Paid', paid_at = ? "
                    "WHERE payment_id = ?",
                    (mode, paid_at, payment["payment_id"])
                )
                cur.execute(
                    "UPDATE bookings SET status = 'Confirmed' "
                    "WHERE booking_id = ? AND status = 'Pending'",
                    (booking_id,)
                )
                conn.commit()
                return True, {"amount": payment["amount"], "mode": mode, "paid_at": paid_at}
            except Exception as e:
                return False, str(e)

    def get_all(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT py.payment_id, b.ticket_number, p.full_name,
                       py.amount, py.mode, py.status, py.paid_at
                FROM payments py
                JOIN bookings b ON py.booking_id = b.booking_id
                JOIN passengers p ON b.passenger_id = p.passenger_id
                ORDER BY py.paid_at DESC
            """)
            return [dict(r) for r in cur.fetchall()]

    def get_by_booking(self, booking_id):
        return self._get_by_id("payments", "booking_id", booking_id)


payment_model = PaymentRepository()
PAYMENT_MODES = PaymentRepository.MODES
