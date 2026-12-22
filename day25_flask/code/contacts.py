"""
Day 24: suppliers and customers.

Both have the same details (code, name, phone, email),
so one Contact class is used for both.
"""


class Contact:
    """One supplier or one customer."""

    def __init__(self, code: str, name: str, phone: str, email: str = ""):
        self.code = code
        self.name = name
        self.phone = phone
        self.email = email

    def to_dict(self) -> dict:
        # The code is the key in suppliers.json and customers.json.
        return {"name": self.name, "phone": self.phone, "email": self.email}

    @classmethod
    def from_dict(cls, code: str, data: dict):
        return cls(code, data["name"], data["phone"], data["email"])


class ContactManager:
    """
    Manage one group of contacts: the suppliers, or the customers.
    kind is "Supplier" or "Customer", used in error messages.
    """

    def __init__(self, contacts: dict, kind: str):
        self.contacts = contacts
        self.kind = kind

    def find_contact(self, code: str) -> Contact | None:
        """
        Return the contact for a code, or None if not found.
        """

        return self.contacts.get(code.strip().upper())

    def get_contact(self, code: str) -> Contact:
        """
        Return the contact for a code.
        Raise ValueError if it is not found.
        """

        contact = self.find_contact(code)

        if contact is None:

            raise ValueError(f"{self.kind} not found.")

        return contact

    def add_contact(self, code: str, name: str, phone: str, email: str = "") -> Contact:
        """
        Add a new contact after checking its details.
        """

        code = code.strip().upper()

        if not code:

            raise ValueError(f"{self.kind} code cannot be empty.")

        if not name.strip():

            raise ValueError(f"{self.kind} name cannot be empty.")

        if not phone.strip():

            raise ValueError("Phone cannot be empty.")

        if code in self.contacts:

            raise ValueError(f"{self.kind} code already exists.")

        contact = Contact(code, name.strip(), phone.strip(), email.strip())

        self.contacts[code] = contact

        return contact
