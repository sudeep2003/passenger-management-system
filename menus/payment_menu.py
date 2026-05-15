from models import payment as payment_model
from models import booking as booking_model
from utils.display import print_header, print_table, print_success, print_error, pause

MODES = ("Cash", "Card", "UPI")


def show_admin():
    while True:
        print_header("Manage Payments (Admin)")
        print("  [1] List All Payments")
        print("  [2] Record Payment for Booking")
        print("  [0] Back")

        choice = input("\n  Select: ").strip()
        if choice == "1":
            _list_all()
        elif choice == "2":
            _pay(admin=True)
        elif choice == "0":
            break
        else:
            print_error("Invalid option.")


def show_user(passenger_id):
    while True:
        print_header("My Payments")
        print("  [1] View My Pending Payments")
        print("  [2] Make Payment")
        print("  [0] Back")

        choice = input("\n  Select: ").strip()
        if choice == "1":
            _my_pending(passenger_id)
        elif choice == "2":
            _pay_own(passenger_id)
        elif choice == "0":
            break
        else:
            print_error("Invalid option.")


def _list_all():
    print_header("All Payments")
    rows = payment_model.get_all()
    print_table(
        ["Ticket", "Passenger", "Amount", "Mode", "Status", "Paid At"],
        [(r["ticket_number"], r["full_name"], f"₹{r['amount']:.2f}",
            r["mode"], r["status"], r["paid_at"] or "-") for r in rows]
    )
    pause()


def _pay(admin=True):
    bid = input("  Booking ID: ").strip()
    mode = _select_mode()
    if not mode:
        return
    ok, result = payment_model.pay(bid, mode)
    if ok:
        print_success(f"Payment of ₹{result['amount']:.2f} via {result['mode']} recorded.")
    else:
        print_error(result)
    pause()


def _select_mode():
    print("  " + " | ".join(f"[{i+1}] {m}" for i, m in enumerate(MODES)))
    choice = input("  Select payment mode: ").strip()
    try:
        return MODES[int(choice) - 1]
    except (ValueError, IndexError):
        print_error("Invalid mode.")
        return None


def _my_pending(passenger_id):
    rows = booking_model.get_by_passenger(passenger_id)
    pending = [r for r in rows if r["status"] == "Pending"]
    if not pending:
        print_error("No pending payments.")
        pause()
        return
    print_table(
        ["Booking ID", "Ticket", "Source", "Destination", "Seats"],
        [(r["booking_id"], r["ticket_number"], r["source"], r["destination"], r["seats_requested"])
         for r in pending]
    )
    pause()


def _pay_own(passenger_id):
    rows = booking_model.get_by_passenger(passenger_id)
    pending = [r for r in rows if r["status"] == "Pending"]
    if not pending:
        print_error("No pending payments.")
        pause()
        return

    print_table(
        ["#", "Ticket", "Source", "Destination", "Seats"],
        [(i+1, r["ticket_number"], r["source"], r["destination"], r["seats_requested"])
         for i, r in enumerate(pending)]
    )
    try:
        idx = int(input("  Select # to pay: ").strip()) - 1
        booking_id = pending[idx]["booking_id"]
    except (ValueError, IndexError):
        print_error("Invalid selection.")
        pause()
        return

    mode = _select_mode()
    if not mode:
        return
    ok, result = payment_model.pay(booking_id, mode)
    if ok:
        print_success(f"Payment of ₹{result['amount']:.2f} via {result['mode']} confirmed!")
    else:
        print_error(result)
    pause()
