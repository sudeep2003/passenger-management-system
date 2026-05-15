from models import vehicle as vehicle_model
from utils.display import print_header, print_table, print_success, print_error, pause
from utils.validators import is_positive_integer

VEHICLE_TYPES = ("Bus", "Car", "Van")


def show():
    while True:
        print_header("Manage Vehicles")
        print("  [1] List All Vehicles")
        print("  [2] Add Vehicle")
        print("  [3] Edit Vehicle")
        print("  [4] Activate / Deactivate Vehicle")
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
    print_header("All Vehicles")
    rows = vehicle_model.get_all()
    print_table(
        ["Vehicle ID", "Number", "Type", "Capacity", "Status"],
        [(r["vehicle_id"], r["vehicle_number"], r["type"], r["capacity"], r["status"]) for r in rows]
    )
    pause()


def _prompt_type(current=None):
    print(f"  Types: " + " | ".join(f"[{i+1}] {t}" for i, t in enumerate(VEHICLE_TYPES)))
    choice = input("  Select type: ").strip()
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(VEHICLE_TYPES):
            return VEHICLE_TYPES[idx]
    except ValueError:
        pass
    return current


def _add():
    print_header("Add Vehicle")
    number = input("  Vehicle Number: ").strip()
    v_type = _prompt_type()
    capacity = input("  Capacity: ").strip()

    if not number:
        print_error("Vehicle number cannot be empty.")
        pause()
        return
    if v_type not in VEHICLE_TYPES:
        print_error("Invalid vehicle type.")
        pause()
        return
    if not is_positive_integer(capacity):
        print_error("Capacity must be a positive integer.")
        pause()
        return

    ok, msg = vehicle_model.add(number, v_type, capacity)
    print_success(msg) if ok else print_error(msg)
    pause()


def _edit():
    vid = input("  Vehicle ID: ").strip()
    v = vehicle_model.get_by_id(vid)
    if not v:
        print_error("Vehicle not found.")
        pause()
        return

    number = input(f"  Vehicle Number [{v['vehicle_number']}]: ").strip() or v["vehicle_number"]
    v_type = _prompt_type(v["type"])
    capacity = input(f"  Capacity [{v['capacity']}]: ").strip() or str(v["capacity"])

    if v_type not in VEHICLE_TYPES:
        print_error("Invalid vehicle type.")
        pause()
        return
    if not is_positive_integer(capacity):
        print_error("Capacity must be a positive integer.")
        pause()
        return

    ok, msg = vehicle_model.update(vid, number, v_type, capacity)
    print_success(msg) if ok else print_error(msg)
    pause()


def _toggle_status():
    vid = input("  Vehicle ID: ").strip()
    v = vehicle_model.get_by_id(vid)
    if not v:
        print_error("Vehicle not found.")
        pause()
        return

    new_status = "Inactive" if v["status"] == "Active" else "Active"
    confirm = input(f"  Set status to '{new_status}'? (y/n): ").strip().lower()
    if confirm == "y":
        ok, msg = vehicle_model.set_status(vid, new_status)
        print_success(msg) if ok else print_error(msg)
    pause()
