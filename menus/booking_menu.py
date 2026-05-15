from models import booking as booking_model
from models import trip as trip_model
from utils.display import print_header, print_table, print_success, print_error, pause
from utils.validators import is_positive_integer


def show_admin():
    while True:
        print_header("Manage Bookings (Admin)")
        print("  [1] List All Bookings")
        print("  [2] View Booking Details")
        print("  [3] Cancel Booking")
        print("  [0] Back")

        choice = input("\n  Select: ").strip()
        if choice == "1":
            _list_all()
        elif choice == "2":
            _view()
        elif choice == "3":
            _cancel()
        elif choice == "0":
            break
        else:
            print_error("Invalid option.")


def show_user(passenger_id):
    while True:
        print_header("My Bookings")
        print("  [1] View My Bookings")
        print("  [2] Book a Trip")
        print("  [3] Cancel a Booking")
        print("  [0] Back")

        choice = input("\n  Select: ").strip()
        if choice == "1":
            _my_bookings(passenger_id)
        elif choice == "2":
            _book_trip(passenger_id)
        elif choice == "3":
            _cancel_own(passenger_id)
        elif choice == "0":
            break
        else:
            print_error("Invalid option.")


def _list_all():
    print_header("All Bookings")
    rows = booking_model.get_all()
    print_table(
        ["Ticket", "Passenger", "Source", "Destination", "Departure", "Seats", "Status"],
        [(r["ticket_number"], r["full_name"], r["source"], r["destination"],
            r["departure_time"], r["seats_requested"], r["status"]) for r in rows]
    )
    pause()


def _view():
    bid = input("  Booking ID: ").strip()
    b = booking_model.get_by_id(bid)
    if not b:
        print_error("Booking not found.")
        pause()
        return
    print_header(f"Booking: {b['ticket_number']}")
    print(f"  Passenger  : {b['full_name']}")
    print(f"  Route      : {b['source']} → {b['destination']}")
    print(f"  Departure  : {b['departure_time']}")
    print(f"  Arrival    : {b['arrival_time']}")
    print(f"  Seats      : {b['seats_requested']}")
    print(f"  Fare/seat  : ₹{b['fare']}")
    print(f"  Total      : ₹{b['fare'] * b['seats_requested']:.2f}")
    print(f"  Status     : {b['status']}")
    pause()


def _cancel():
    bid = input("  Booking ID: ").strip()
    confirm = input("  Confirm cancel? (y/n): ").strip().lower()
    if confirm == "y":
        ok, msg = booking_model.cancel(bid)
        print_success(msg) if ok else print_error(msg)
    pause()


def _my_bookings(passenger_id):
    print_header("My Bookings")
    rows = booking_model.get_by_passenger(passenger_id)
    print_table(
        ["Ticket", "Source", "Destination", "Departure", "Seats", "Status"],
        [(r["ticket_number"], r["source"], r["destination"],
            r["departure_time"], r["seats_requested"], r["status"]) for r in rows]
    )
    pause()


def _book_trip(passenger_id):
    print_header("Book a Trip")
    trips = trip_model.get_available()
    if not trips:
        print_error("No available trips at the moment.")
        pause()
        return

    print_table(
        ["#", "Source", "Destination", "Vehicle", "Departure", "Fare", "Seats"],
        [(i+1, t["source"], t["destination"], t["vehicle_number"],
            t["departure_time"], f"₹{t['fare']}", t["seats_available"]) for i, t in enumerate(trips)]
    )

    try:
        idx = int(input("  Select trip #: ").strip()) - 1
        trip_id = trips[idx]["trip_id"]
        max_seats = trips[idx]["seats_available"]
    except (ValueError, IndexError):
        print_error("Invalid selection.")
        pause()
        return

    seats = input(f"  Seats to book (max {max_seats}): ").strip()
    if not is_positive_integer(seats) or int(seats) > max_seats:
        print_error("Invalid number of seats.")
        pause()
        return

    ok, result = booking_model.create(passenger_id, trip_id, int(seats))
    if ok:
        print_success(f"Booking created! Ticket: {result['ticket_number']}  Amount due: ₹{result['amount']:.2f}")
        print("  Pay from My Payments to confirm your booking.")
    else:
        print_error(result)
    pause()


def _cancel_own(passenger_id):
    rows = booking_model.get_by_passenger(passenger_id)
    active = [r for r in rows if r["status"] not in ("Cancelled",)]
    if not active:
        print_error("No active bookings to cancel.")
        pause()
        return

    print_table(
        ["#", "Ticket", "Source", "Destination", "Departure", "Status"],
        [(i+1, r["ticket_number"], r["source"], r["destination"], r["departure_time"], r["status"])
            for i, r in enumerate(active)]
    )
    try:
        idx = int(input("  Select # to cancel: ").strip()) - 1
        booking_id = active[idx]["booking_id"]
    except (ValueError, IndexError):
        print_error("Invalid selection.")
        pause()
        return

    confirm = input("  Confirm cancel? (y/n): ").strip().lower()
    if confirm == "y":
        ok, msg = booking_model.cancel(booking_id)
        print_success(msg) if ok else print_error(msg)
    pause()
