from models import route as route_model
from utils.display import print_header, print_table, print_success, print_error, pause
from utils.validators import is_positive_number


def show():
    while True:
        print_header("Manage Routes")
        print("  [1] List All Routes")
        print("  [2] Add Route")
        print("  [3] Edit Route")
        print("  [4] Activate / Deactivate Route")
        print("  [0] Back")

        choice = input("\n  Select: ").strip()
        if choice == "1":
            _list_all()
        elif choice == "2":
            _add()
        elif choice == "3":
            _edit()
        elif choice == "4":
            _toggle_status()
        elif choice == "0":
            break
        else:
            print_error("Invalid option.")


def _list_all():
    print_header("All Routes")
    rows = route_model.get_all()
    print_table(
        ["Route ID", "Source", "Destination", "Distance (km)", "Status"],
        [(r["route_id"], r["source"], r["destination"], r["distance"], r["status"]) for r in rows]
    )
    pause()


def _add():
    print_header("Add Route")
    source = input("  Source: ").strip()
    destination = input("  Destination: ").strip()
    distance = input("  Distance (km): ").strip()

    if not source or not destination:
        print_error("Source and destination cannot be empty.")
        pause()
        return
    if not is_positive_number(distance):
        print_error("Distance must be a positive number.")
        pause()
        return

    ok, msg = route_model.add(source, destination, distance)
    print_success(msg) if ok else print_error(msg)
    pause()


def _edit():
    rid = input("  Route ID: ").strip()
    r = route_model.get_by_id(rid)
    if not r:
        print_error("Route not found.")
        pause()
        return

    source = input(f"  Source [{r['source']}]: ").strip() or r["source"]
    destination = input(f"  Destination [{r['destination']}]: ").strip() or r["destination"]
    distance = input(f"  Distance [{r['distance']}]: ").strip() or str(r["distance"])

    if not is_positive_number(distance):
        print_error("Distance must be a positive number.")
        pause()
        return

    ok, msg = route_model.update(rid, source, destination, distance)
    print_success(msg) if ok else print_error(msg)
    pause()


def _toggle_status():
    rid = input("  Route ID: ").strip()
    r = route_model.get_by_id(rid)
    if not r:
        print_error("Route not found.")
        pause()
        return

    new_status = "Inactive" if r["status"] == "Active" else "Active"
    confirm = input(f"  Set status to '{new_status}'? (y/n): ").strip().lower()
    if confirm == "y":
        ok, msg = route_model.set_status(rid, new_status)
        print_success(msg) if ok else print_error(msg)
    pause()
