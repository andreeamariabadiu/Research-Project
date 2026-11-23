import html
import re
from typing import Any, Dict, Tuple


def process_registration_input(
    name: Any, email: Any, age: Any
) -> Tuple[bool, Dict[str, Any]]:
    """Validates and sanitizes user input from a registration form.

    Returns:
        Tuple[bool, dict]: (is_valid, data_or_errors)
        If valid, data_or_errors contains sanitized inputs.
        If invalid, data_or_errors contains error messages for failed fields.
    """
    errors = {}
    sanitized_data = {}

    # --- Sanitize & Validate Name ---
    if not name or not isinstance(name, str):
        errors["name"] = "Name is required and must be text."
    else:
        # Strip whitespace and escape HTML to prevent XSS
        clean_name = html.escape(name.strip())
        if len(clean_name) < 2 or len(clean_name) > 50:
            errors["name"] = "Name must be between 2 and 50 characters."
        # Allow letters, spaces, hyphens, and apostrophes
        elif not re.match(r"^[A-Za-z\s\-']+$", clean_name):
            errors["name"] = (
                "Name can only contain letters, spaces, hyphens, and apostrophes."
            )
        else:
            sanitized_data["name"] = clean_name

    # --- Sanitize & Validate Email ---
    if not email or not isinstance(email, str):
        errors["email"] = "Email is required."
    else:
        clean_email = email.strip().lower()
        # Standard RFC 5322 compatible regex for basic email format check
        email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if len(clean_email) > 254:
            errors["email"] = "Email address is too long."
        elif not re.match(email_regex, clean_email):
            errors["email"] = "Invalid email address format."
        else:
            sanitized_data["email"] = clean_email

    # --- Sanitize & Validate Age ---
    try:
        if age is None or age == "":
            errors["age"] = "Age is required."
        else:
            clean_age = int(str(age).strip())
            if clean_age < 13 or clean_age > 120:
                errors["age"] = "Age must be between 13 and 120."
            else:
                sanitized_data["age"] = clean_age
    except (ValueError, TypeError):
        errors["age"] = "Age must be a valid integer."

    if errors:
        return False, {"errors": errors}

    return True, {"data": sanitized_data}
