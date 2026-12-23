"""
Day 27: the accounts of the store operators.

Accounts are saved in data/users.json. The file has a HASH of each password,
never the password itself. The file is in .gitignore, so Git does not upload it.
"""

from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash

from storage import DATA_FOLDER, Storage


class AccountManager:
    """Create accounts and check logins."""

    def __init__(self, data_folder: Path = DATA_FOLDER):
        self.users_file = Path(data_folder) / "users.json"

        # A dictionary: username -> password hash
        self.users = Storage.read_json_file(self.users_file, {})

    def has_accounts(self) -> bool:
        """
        True if there is at least one account.
        """

        return len(self.users) > 0

    def account_exists(self, username: str) -> bool:
        """
        True if there is an account with this username.
        """

        return username in self.users

    def create_account(self, username: str, password: str) -> str:
        """
        Check the username, and save a new account.
        Return the clean username, or raise ValueError.
        """

        # "Ravi" and "ravi" are the same user.
        username = username.strip().lower()

        if not username.isalnum():

            raise ValueError("Username can have only letters and numbers.")

        if self.account_exists(username):

            raise ValueError("This username is already taken.")

        # Save the HASH, never the password.
        self.users[username] = generate_password_hash(password)

        Storage.write_json_file(self.users_file, self.users)

        return username

    def check_login(self, username: str, password: str) -> bool:
        """
        True if the username exists and the password is right.
        """

        username = username.strip().lower()

        if not self.account_exists(username):

            return False

        return check_password_hash(self.users[username], password)
