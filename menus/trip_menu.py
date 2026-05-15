from models import trip as trip_model
from models import route as route_model
from models import vehicle as vehicle_model
from utils.display import print_header, print_table, print_success, print_error, pause
from utils.validators import is_valid_date, is_positive_number

STATUSES = ("Scheduled", "Running", "Completed", "Cancelled")


def show():
    while True:
        print_header("Manage Trips")
        print("  [1] List All Trips")
        print("  [2] Add Trip")
        print("  [3] Edit Trip (time/fare)")
        print("  [4] Update Trip Status")
        print("  [0] Back")

        choice = input("\n  Select: ").strip()
        if choice == "1":
            _list_all()
        elif choice == "2":
            _add()
        elif choice == "3":
            _edit()
        elif choice == "4":
            _update_status()
        elif choice == "0":
            break
        else:
            print_error("Invalid option.")


def _list_all():
    print_header("All Trips")
    rows = trip_model.get_all()
    print_table(
        ["Trip ID", "Source", "Destination", "Vehicle", "Departure", "Arrival", "Fare", "Seats", "Status"],
        [(r["trip_id"], r["source"], r["destination"], r["vehicle_number"],
          r["departure_time"], r["arrival_time"], r["fare"], r["seats_available"], r["status"])
         for r in rows]
    )
    pause()


def _add():
    print_header("Add Trip")
    routes = route_model.get_active()
    if not routes:
        print_error("No active routes available.")
        pause()
        return
    print_table(["#", "Route ID", "Source", "Destination", "Distance"],
                [(i+1, r["route_id"], r["source"], r["destination"], r["distance"]) for i, r in enumerate(routes)])
    try:
        r_idx = int(input("  Select route #: ").strip()) - 1
        route_id = routes[r_idx]["route_id"]
    except (ValueError, IndexError):
        print_error("Invalid selection.")
        pause()
        return

    vehicles = vehicle_model.get_active()
    if not vehicles:
        print_error("No active vehicles available.")
        pause()
        return
    print_table(["#", "Vehicle ID", "Number", "Type", "Capacity"],
                [(i+1, v["vehicle_id"], v["vehicle_number"], v["type"], v["capacity"]) for i, v in enumerate(vehicles)])
    try:
        v_idx = int(input("  Select vehicle #: ").strip()) - 1
        vehicle_id = vehicles[v_idx]["vehicle_id"]
    except (ValueError, IndexError):
        print_error("Invalid selection.")
        pause()
        return

    departure = input("  Departure (YYYY-MM-DD HH:MM): ").strip()
    arrival = input("  Arrival   (YYYY-MM-DD HH:MM): ").strip()
    fare = input("  Fare (₹): ").strip()

    if not is_valid_date(departure) or not is_valid_date(arrival):
        print_error("Invalid date format. Use YYYY-MM-DD HH:MM.")
        pause()
        return
    if not is_positive_number(fare):
        print_error("Fare must be a positive number.")
        pause()
        return

    ok, msg = trip_model.add(route_id, vehicle_id, departure, arrival, fare)
    print_success(msg) if ok else print_error(msg)
    pause()


def _edit():
    tid = input("  Trip ID: ").strip()
    t = trip_model.get_by_id(tid)
    if not t:
        print_error("Trip not found.")
        pause()
        return

    departure = input(f"  Departure [{t['departure_time']}]: ").strip() or t["departure_time"]
    arrival = input(f"  Arrival   [{t['arrival_time']}]: ").strip() or t["arrival_time"]
    fare = input(f"  Fare [{t['fare']}]: ").strip() or str(t["fare"])

    if not is_valid_date(departure) or not is_valid_date(arrival):
        print_error("Invalid date format.")
        pause()
        return
    if not is_positive_number(fare):
        print_error("Fare must be a positive number.")
        pause()
        return

    ok, msg = trip_model.update(tid, departure, arrival, fare)
    print_success(msg) if ok else print_error(msg)
    pause()


def _update_status():
    tid = input("  Trip ID: ").strip()
    t = trip_model.get_by_id(tid)
    if not t:
        print_error("Trip not found.")
        pause()
        return

    print(f"  Current status: {t['status']}")
    print("  " + " | ".join(f"[{i+1}] {s}" for i, s in enumerate(STATUSES)))
    try:
        idx = int(input("  New status #: ").strip()) - 1
        new_status = STATUSES[idx]
    except (ValueError, IndexError):
        print_error("Invalid selection.")
        pause()
        return

    ok, msg = trip_model.update_status(tid, new_status)
    print_success(msg) if ok else print_error(msg)
    pause()
