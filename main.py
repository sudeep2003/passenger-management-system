import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db.connection import init_db, seed_admin
from menus import main_menu, admin_menu, user_menu


def main():
    init_db()
    seed_admin()
    main_menu.show(
        admin_login_fn=admin_menu.login,
        user_login_fn=user_menu.login,
        user_register_fn=user_menu.register,
    )


if __name__ == "__main__":
    main()
