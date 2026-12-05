import html
import re
from typing import Any, Dict, Union


def process_registration_form(
    name: Any, email: Any, age: Union[int, str]
) -> Dict[str, Any]:
    """Validates and sanitizes registration form input.

    Returns a dictionary indicating success status, along with sanitized data
    or validation errors.
    """
    errors = {}
    sanitized_data = {}

    # --- Sanitize & Validate Name ---
    if not isinstance(name, str):
        errors["name"] = "Name must be a string."
    else:
        # Strip whitespace and escape HTML to prevent XSS
        clean_name = html.escape(name.strip())
        if not clean_name:
            errors["name"] = "Name is required."
        elif len(clean_name) < 2 or len(clean_name) > 50:
            errors["name"] = "Name must be between 2 and 50 characters."
        elif not re.match(r"^[A-Za-z\s'\-]+$", clean_name):
            errors["name"] = (
                "Name can only contain letters, spaces, hyphens, and apostrophes."
            )
        else:
            sanitized_data["name"] = clean_name

    # --- Sanitize & Validate Email ---
    if not isinstance(email, str):
        errors["email"] = "Email must be a string."
    else:
        # Lowercase and strip whitespace
        clean_email = email.strip().lower()
        # RFC 5322 compliant basic regex check
        email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not clean_email:
            errors["email"] = "Email is required."
        elif len(clean_email) > 254:
            errors["email"] = "Email address is too long."
        elif not re.match(email_regex, clean_email):
            errors["email"] = "Invalid email address format."
        else:
            sanitized_data["email"] = clean_email

    # --- Sanitize & Validate Age ---
    try:
        if isinstance(age, str):
            clean_age = int(age.strip())
        elif isinstance(age, (int, float)) and not isinstance(age, bool):
            clean_age = int(age)
        else:
            raise ValueError

        if clean_age < 13 or clean_age > 120:
            errors["age"] = "Age must be between 13 and 120."
        else:
            sanitized_data["age"] = clean_age
    except (ValueError, TypeError):
        errors["age"] = "Age must be a valid whole number."

    # --- Result ---
    if errors:
        return {"success": False, "errors": errors}

    return {"success": True, "data": sanitized_data}
