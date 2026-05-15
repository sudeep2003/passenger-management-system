from datetime import datetime
from models.base import BaseRepository
from utils.helpers import generate_id, generate_ticket_number


class BookingRepository(BaseRepository):
    def create(self, passenger_id, trip_id, seats_requested):
        with self._db() as conn:
            try:
                cur = conn.cursor()
                cur.execute("BEGIN")

                cur.execute(
                    "SELECT seats_available, fare, status FROM trips WHERE trip_id = ?",
                    (trip_id,)
                )
                trip = cur.fetchone()
                if not trip:
                    conn.rollback()
                    return False, "Trip not found."
                if trip["status"] != "Scheduled":
                    conn.rollback()
                    return False, "Trip is not available for booking."
                if trip["seats_available"] < seats_requested:
                    conn.rollback()
                    return False, f"Only {trip['seats_available']} seat(s) available."

                booking_id = generate_id()
                ticket_number = generate_ticket_number()
                created_at = datetime.now().isoformat()

                cur.execute(
                    """INSERT INTO bookings
                           (booking_id, ticket_number, passenger_id, trip_id,
                            seats_requested, created_at)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (booking_id, ticket_number, passenger_id, trip_id,
                     seats_requested, created_at)
                )
                cur.execute(
                    "UPDATE trips SET seats_available = seats_available - ? WHERE trip_id = ?",
                    (seats_requested, trip_id)
                )

                amount = trip["fare"] * seats_requested
                cur.execute(
                    "INSERT INTO payments (payment_id, booking_id, amount, mode, status) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (generate_id(), booking_id, amount, "Cash", "Pending")
                )

                conn.commit()
                return True, {"booking_id": booking_id, "ticket_number": ticket_number,
                              "amount": amount}
            except Exception as e:
                conn.rollback()
                return False, str(e)

    def cancel(self, booking_id):
        with self._db() as conn:
            try:
                cur = conn.cursor()
                cur.execute("SELECT * FROM bookings WHERE booking_id = ?", (booking_id,))
                booking = cur.fetchone()
                if not booking:
                    return False, "Booking not found."
                if booking["status"] == "Cancelled":
                    return False, "Booking already cancelled."

                cur.execute("BEGIN")
                cur.execute(
                    "UPDATE bookings SET status = 'Cancelled' WHERE booking_id = ?",
                    (booking_id,)
                )
                cur.execute(
                    "UPDATE trips SET seats_available = seats_available + ? WHERE trip_id = ?",
                    (booking["seats_requested"], booking["trip_id"])
                )
                cur.execute(
                    "UPDATE payments SET status = 'Failed' "
                    "WHERE booking_id = ? AND status = 'Pending'",
                    (booking_id,)
                )
                conn.commit()
                return True, "Booking cancelled and seats restored."
            except Exception as e:
                conn.rollback()
                return False, str(e)

    def get_all(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT b.booking_id, b.ticket_number, p.full_name,
                       r.source, r.destination, t.departure_time,
                       b.seats_requested, b.status, b.created_at
                FROM bookings b
                JOIN passengers p ON b.passenger_id = p.passenger_id
                JOIN trips t ON b.trip_id = t.trip_id
                JOIN routes r ON t.route_id = r.route_id
                ORDER BY b.created_at DESC
            """)
            return [dict(r) for r in cur.fetchall()]

    def get_by_passenger(self, passenger_id):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT b.booking_id, b.ticket_number, r.source, r.destination,
                       t.departure_time, t.fare, b.seats_requested, b.status, b.created_at
                FROM bookings b
                JOIN trips t ON b.trip_id = t.trip_id
                JOIN routes r ON t.route_id = r.route_id
                WHERE b.passenger_id = ?
                ORDER BY b.created_at DESC
            """, (passenger_id,))
            return [dict(r) for r in cur.fetchall()]

    def get_by_id(self, booking_id):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT b.*, p.full_name, r.source, r.destination,
                       t.departure_time, t.arrival_time, t.fare
                FROM bookings b
                JOIN passengers p ON b.passenger_id = p.passenger_id
                JOIN trips t ON b.trip_id = t.trip_id
                JOIN routes r ON t.route_id = r.route_id
                WHERE b.booking_id = ?
            """, (booking_id,))
            row = cur.fetchone()
            return dict(row) if row else None

    def confirm(self, booking_id):
        with self._db() as conn:
            try:
                cur = conn.cursor()
                cur.execute(
                    "UPDATE bookings SET status = 'Confirmed' "
                    "WHERE booking_id = ? AND status = 'Pending'",
                    (booking_id,)
                )
                if cur.rowcount == 0:
                    return False, "Booking not found or not in Pending state."
                conn.commit()
                return True, "Booking confirmed."
            except Exception as e:
                return False, str(e)


booking_model = BookingRepository()
