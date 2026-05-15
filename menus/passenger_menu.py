from models import passenger as passenger_model
from utils.display import print_header, print_table, print_success, print_error, pause
from utils.validators import is_valid_email, is_valid_phone


def show():
    while True:
        print_header("Manage Passengers")
        print("  [1] List All Passengers")
        print("  [2] Search Passenger")
        print("  [3] View Passenger Details")
        print("  [4] Edit Passenger")
        print("  [5] Activate / Deactivate Passenger")
        print("  [0] Back")

        choice = input("\n  Select: ").strip()

        if choice == "1":
            _list_all()
        elif choice == "2":
            _search()
        elif choice == "3":
            _view()
        elif choice == "4":
            _edit()
        elif choice == "5":
            _toggle_status()
        elif choice == "0":
            break
        else:
            print_error("Invalid option.")


def _list_all():
    print_header("All Passengers")
    rows = passenger_model.get_all()
    print_table(
        ["Name", "Phone", "Email", "Address", "Status"],
        [(r["full_name"], r["phone"], r["email"], r["address"], r["status"]) for r in rows]
    )
    pause()


def _search():
    keyword = input("  Search (name/phone/email): ").strip()
    if not keyword:
        return
    rows = passenger_model.search(keyword)
    print_table(
        ["Name", "Phone", "Email", "Status"],
        [(r["full_name"], r["phone"], r["email"], r["status"]) for r in rows]
    )
    pause()


def _view():
    pid = input("  Passenger ID: ").strip()
    p = passenger_model.get_by_id(pid)
    if not p:
        print_error("Passenger not found.")
        pause()
        return
    print_header(f"Passenger: {p['full_name']}")
    print(f"  ID      : {p['passenger_id']}")
    print(f"  Phone   : {p['phone']}")
    print(f"  Email   : {p['email']}")
    print(f"  Address : {p['address']}")
    print(f"  Status  : {p['status']}")
    pause()


def _edit():
    pid = input("  Passenger ID: ").strip()
    p = passenger_model.get_by_id(pid)
    if not p:
        print_error("Passenger not found.")
        pause()
        return

    full_name = input(f"  Full Name [{p['full_name']}]: ").strip() or p["full_name"]
    phone = input(f"  Phone [{p['phone']}]: ").strip() or p["phone"]
    address = input(f"  Address [{p['address']}]: ").strip() or p["address"]

    if not is_valid_phone(phone):
        print_error("Invalid phone number.")
        pause()
        return

    ok, msg = passenger_model.update(pid, full_name, phone, address)
    print_success(msg) if ok else print_error(msg)
    pause()


def _toggle_status():
    pid = input("  Passenger ID: ").strip()
    p = passenger_model.get_by_id(pid)
    if not p:
        print_error("Passenger not found.")
        pause()
        return

    new_status = "Inactive" if p["status"] == "Active" else "Active"
    confirm = input(f"  Set status to '{new_status}'? (y/n): ").strip().lower()
    if confirm == "y":
        ok, msg = passenger_model.set_status(pid, new_status)
        print_success(msg) if ok else print_error(msg)
    pause()
