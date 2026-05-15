from models.base import BaseRepository


class ReportRepository(BaseRepository):
    def revenue(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT
                    SUM(CASE WHEN status = 'Paid' THEN amount ELSE 0 END) AS total_paid,
                    SUM(CASE WHEN status = 'Pending' THEN amount ELSE 0 END) AS total_pending,
                    COUNT(*) AS total_transactions
                FROM payments
            """)
            return dict(cur.fetchone())

    def occupancy(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT r.source, r.destination, t.departure_time,
                       v.capacity, t.seats_available,
                       (v.capacity - t.seats_available) AS booked,
                       t.status
                FROM trips t
                JOIN routes r ON t.route_id = r.route_id
                JOIN vehicles v ON t.vehicle_id = v.vehicle_id
                ORDER BY t.departure_time DESC
            """)
            return [dict(r) for r in cur.fetchall()]

    def top_routes(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT r.source, r.destination,
                       COUNT(b.booking_id) AS total_bookings,
                       SUM(b.seats_requested) AS total_seats
                FROM bookings b
                JOIN trips t ON b.trip_id = t.trip_id
                JOIN routes r ON t.route_id = r.route_id
                WHERE b.status != 'Cancelled'
                GROUP BY r.route_id
                ORDER BY total_bookings DESC
                LIMIT 10
            """)
            return [dict(r) for r in cur.fetchall()]

    def passenger_summary(self):
        with self._db() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT p.full_name, p.email,
                       COUNT(b.booking_id) AS total_bookings,
                       SUM(b.seats_requested) AS total_seats,
                       SUM(py.amount) AS total_spent
                FROM passengers p
                LEFT JOIN bookings b
                    ON p.passenger_id = b.passenger_id AND b.status != 'Cancelled'
                LEFT JOIN payments py
                    ON b.booking_id = py.booking_id AND py.status = 'Paid'
                GROUP BY p.passenger_id
                ORDER BY total_bookings DESC
            """)
            return [dict(r) for r in cur.fetchall()]


report_model = ReportRepository()
