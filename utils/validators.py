import re
from datetime import datetime


def is_valid_email(email: str) -> bool:
    pattern = r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email.strip()))


def is_valid_phone(phone: str) -> bool:
    return phone.strip().isdigit() and len(phone.strip()) == 10


def is_valid_date(dt_str: str) -> bool:
    try:
        datetime.fromisoformat(dt_str.strip())
        return True
    except ValueError:
        return False


def is_positive_number(value: str) -> bool:
    try:
        return float(value) > 0
    except ValueError:
        return False


def is_positive_integer(value: str) -> bool:
    try:
        return int(value) > 0
    except ValueError:
        return False
