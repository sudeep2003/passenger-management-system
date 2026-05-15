def print_table(headers: list, rows: list):
    if not rows:
        print("  (no records found)")
        return

    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    separator = "+-" + "-+-".join("-" * w for w in col_widths) + "-+"
    header_row = "| " + " | ".join(str(h).ljust(col_widths[i]) for i, h in enumerate(headers)) + " |"

    print(separator)
    print(header_row)
    print(separator)
    for row in rows:
        print("| " + " | ".join(str(cell).ljust(col_widths[i]) for i, cell in enumerate(row)) + " |")
    print(separator)


def print_success(msg: str):
    print(f"  [OK] {msg}")


def print_error(msg: str):
    print(f"  [ERROR] {msg}")


def print_header(title: str):
    line = "=" * (len(title) + 4)
    print(f"\n{line}")
    print(f"  {title}")
    print(f"{line}")


def pause():
    input("\n  Press Enter to continue...")
