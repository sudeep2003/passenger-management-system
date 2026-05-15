from models.report import report_model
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
    row = report_model.revenue()
    print(f"  Total Revenue (Paid)    : ₹{row['total_paid'] or 0:.2f}")
    print(f"  Pending Payments        : ₹{row['total_pending'] or 0:.2f}")
    print(f"  Total Transactions      : {row['total_transactions']}")
    pause()


def _occupancy():
    print_header("Trip Occupancy Report")
    rows = report_model.occupancy()
    print_table(
        ["Source", "Destination", "Departure", "Capacity", "Available", "Booked", "Status"],
        [(r["source"], r["destination"], r["departure_time"],
          r["capacity"], r["seats_available"], r["booked"], r["status"]) for r in rows]
    )
    pause()


def _top_routes():
    print_header("Top Routes by Bookings")
    rows = report_model.top_routes()
    print_table(
        ["Source", "Destination", "Bookings", "Total Seats"],
        [(r["source"], r["destination"], r["total_bookings"], r["total_seats"]) for r in rows]
    )
    pause()


def _passenger_summary():
    print_header("Passenger Booking Summary")
    rows = report_model.passenger_summary()
    print_table(
        ["Name", "Email", "Bookings", "Seats", "Total Spent"],
        [(r["full_name"], r["email"], r["total_bookings"] or 0,
          r["total_seats"] or 0, f"₹{r['total_spent'] or 0:.2f}") for r in rows]
    )
    pause()
