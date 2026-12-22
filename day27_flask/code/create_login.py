"""
Day 27: PROVIDED. Create the login of the store operator.

Run once:  python create_login.py

It asks for a username and a password, and writes the file .env.
The file has a HASH of the password, never the password itself.
.env is secret. It is in .gitignore, so Git does not upload it.
"""

import secrets
from getpass import getpass
from pathlib import Path

from werkzeug.security import generate_password_hash

ENV_FILE = Path(__file__).parent / ".env"


def main() -> None:
    username = input("Username (letters and numbers): ").strip()

    if not username.isalnum():
        print("Error: Use only letters and numbers.")
        return

    # getpass() works like input(), but it does not show what you type.
    password = getpass("Password (at least 8 characters): ")

    if len(password) < 8:
        print("Error: The password is too short.")
        return

    if getpass("Type the password again: ") != password:
        print("Error: The passwords are different.")
        return

    ENV_FILE.write_text(
        f"SECRET_KEY='{secrets.token_hex(32)}'\n"
        f"OPERATOR_USERNAME='{username}'\n"
        f"OPERATOR_PASSWORD_HASH='{generate_password_hash(password)}'\n",
        encoding="utf-8"
    )

    print("Login created. Now run: python web_app.py")


if __name__ == "__main__":
    main()
