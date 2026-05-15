from db.connection import get_connection
from utils.display import print_header, print_table, print_success, pause


def show():
    while True:
        print_header("Reports")
        print("  [1] Revenue Summary")
        print("  [2] Trip Occupancy Report")
        print("  [3] Top Routes by Bookings")
        print("  [4] Passenger Booking Summary")
        print("  [0] Back")

        choice = input("\n  Select: ").strip()
        if choice == "1":
            _revenue()
        elif choice == "2":
            _occupancy()
        elif choice == "3":
            _top_routes()
        elif choice == "4":
            _passenger_summary()
        elif choice == "0":
            break


def _revenue():
    print_header("Revenue Summary")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT
                SUM(CASE WHEN status = 'Paid' THEN amount ELSE 0 END) AS total_paid,
                SUM(CASE WHEN status = 'Pending' THEN amount ELSE 0 END) AS total_pending,
                COUNT(*) AS total_transactions
            FROM payments
        """)
        row = dict(cur.fetchone())
        print(f"  Total Revenue (Paid)    : ₹{row['total_paid'] or 0:.2f}")
        print(f"  Pending Payments        : ₹{row['total_pending'] or 0:.2f}")
        print(f"  Total Transactions      : {row['total_transactions']}")
    finally:
        conn.close()
    pause()


def _occupancy():
    print_header("Trip Occupancy Report")
    conn = get_connection()
    try:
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
        rows = cur.fetchall()
        print_table(
            ["Source", "Destination", "Departure", "Capacity", "Available", "Booked", "Status"],
            [(r["source"], r["destination"], r["departure_time"],
                r["capacity"], r["seats_available"], r["booked"], r["status"]) for r in rows]
        )
    finally:
        conn.close()
    pause()


def _top_routes():
    print_header("Top Routes by Bookings")
    conn = get_connection()
    try:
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
        rows = cur.fetchall()
        print_table(
            ["Source", "Destination", "Bookings", "Total Seats"],
            [(r["source"], r["destination"], r["total_bookings"], r["total_seats"]) for r in rows]
        )
    finally:
        conn.close()
    pause()


def _passenger_summary():
    print_header("Passenger Booking Summary")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT p.full_name, p.email,
                   COUNT(b.booking_id) AS total_bookings,
                   SUM(b.seats_requested) AS total_seats,
                   SUM(py.amount) AS total_spent
            FROM passengers p
            LEFT JOIN bookings b ON p.passenger_id = b.passenger_id AND b.status != 'Cancelled'
            LEFT JOIN payments py ON b.booking_id = py.booking_id AND py.status = 'Paid'
            GROUP BY p.passenger_id
            ORDER BY total_bookings DESC
        """)
        rows = cur.fetchall()
        print_table(
            ["Name", "Email", "Bookings", "Seats", "Total Spent"],
            [(r["full_name"], r["email"], r["total_bookings"] or 0,
              r["total_seats"] or 0, f"₹{r['total_spent'] or 0:.2f}") for r in rows]
        )
    finally:
        conn.close()
    pause()
