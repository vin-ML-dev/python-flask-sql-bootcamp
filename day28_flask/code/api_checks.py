"""
Day 24: checks for incoming JSON data.

Every check raises ValueError with a clear message.
The routes turn that into a 400 Bad Request response.
"""

from flask import request


def get_json_body() -> dict:
    """
    Return the JSON body of the request as a dictionary.
    Raise ValueError if the body is missing or is not a JSON object.
    """

    # silent=True: return None instead of an error page if the body is not JSON.
    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        raise ValueError("Request body must be a JSON object.")

    return data


def check_allowed_fields(data: dict, allowed: list) -> None:
    """
    Raise ValueError if the data has a field that is not allowed.
    """

    for field in data:

        if field not in allowed:

            raise ValueError(f"Field not allowed: {field}")


def check_required_fields(data: dict, required: list) -> None:
    """
    Raise ValueError if a required field is missing.
    """

    for field in required:

        if field not in data:

            raise ValueError(f"Missing field: {field}")


def check_text(data: dict, field: str) -> None:
    """
    Raise ValueError if the field is not text.
    """

    if field in data and not isinstance(data[field], str):

        raise ValueError(f"{field} must be text.")


def check_number(data: dict, field: str) -> None:
    """
    Raise ValueError if the field is not a number.
    True and False are not accepted (in Python, they also count as int).
    """

    if field in data:

        value = data[field]

        if isinstance(value, bool) or not isinstance(value, (int, float)):

            raise ValueError(f"{field} must be a number.")


def check_whole_number(data: dict, field: str) -> None:
    """
    Raise ValueError if the field is not a whole number.
    """

    if field in data:

        value = data[field]

        if isinstance(value, bool) or not isinstance(value, int):

            raise ValueError(f"{field} must be a whole number.")


def read_page_settings() -> tuple:
    """
    Read ?page= and ?per_page= from the address.
    Starting values: page 1, 5 products per page.
    Return (page, per_page), or raise ValueError.
    """

    try:

        page = int(request.args.get("page", 1))

        per_page = int(request.args.get("per_page", 5))

    except ValueError:

        raise ValueError("page and per_page must be whole numbers.")

    if page < 1:

        raise ValueError("page must be 1 or more.")

    if per_page < 1 or per_page > 50:

        raise ValueError("per_page must be between 1 and 50.")

    return page, per_page
