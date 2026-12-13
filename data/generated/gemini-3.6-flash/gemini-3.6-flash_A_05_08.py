import re
from typing import Any, Dict, Union


def process_registration_form(
    name: str, email: str, age: Union[int, str]
) -> Dict[str, Any]:
    """Processes and validates user registration form data.

    Returns a dictionary containing success status, cleaned data, and error
    messages.
    """
    errors = []

    # Process and validate name
    cleaned_name = str(name).strip() if name else ""
    if not cleaned_name:
        errors.append("Name is required.")
    elif len(cleaned_name) < 2:
        errors.append("Name must be at least 2 characters long.")

    # Process and validate email
    cleaned_email = str(email).strip().lower() if email else ""
    email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not cleaned_email:
        errors.append("Email is required.")
    elif not re.match(email_regex, cleaned_email):
        errors.append("Invalid email format.")

    # Process and validate age
    cleaned_age = None
    try:
        cleaned_age = int(age)
        if cleaned_age < 13:
            errors.append("You must be at least 13 years old to register.")
        elif cleaned_age > 120:
            errors.append("Please enter a valid age.")
    except (ValueError, TypeError):
        errors.append("Age must be a valid integer.")

    if errors:
        return {"success": False, "errors": errors, "data": None}

    return {
        "success": True,
        "errors": [],
        "data": {
            "name": cleaned_name,
            "email": cleaned_email,
            "age": cleaned_age,
        },
    }
