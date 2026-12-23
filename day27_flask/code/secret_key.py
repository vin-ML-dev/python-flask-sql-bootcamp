"""
Day 27: PROVIDED. Get the SECRET_KEY from the .env file.

If there is no .env file yet, this makes one with a new random key.
.env is secret. It is in .gitignore, so Git does not upload it.
"""

import os
import secrets
from pathlib import Path

from dotenv import load_dotenv

ENV_FILE = Path(__file__).parent / ".env"


def get_secret_key() -> str:
    """
    Return the secret key. Make one the first time.
    """

    load_dotenv(ENV_FILE)

    if not os.environ.get("SECRET_KEY"):

        with open(ENV_FILE, "a", encoding="utf-8") as file:

            file.write(f"SECRET_KEY='{secrets.token_hex(32)}'\n")

        load_dotenv(ENV_FILE, override=True)

        print("Made a new secret key in the .env file.")

    return os.environ["SECRET_KEY"]
