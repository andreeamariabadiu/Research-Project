import html
import re
from typing import Any, Dict, Tuple


def process_registration(
    name: Any, email: Any, age: Any
) -> Tuple[bool, Dict[str, Any]]:
    """Validates and sanitizes registration input data.

    Returns:
        Tuple[bool, dict]: (is_valid, data_or_errors)
        - If valid: (True, sanitized_data_dict)
        - If invalid: (False, error_messages_dict)
    """
    errors = {}
    sanitized_data = {}

    # 1. Sanitize & Validate Name
    if name is None or not isinstance(name, str):
        errors["name"] = "Name must be a valid string."
    else:
        clean_name = name.strip()
        if not clean_name:
            errors["name"] = "Name cannot be empty."
        elif len(clean_name) < 2 or len(clean_name) > 50:
            errors["name"] = "Name must be between 2 and 50 characters."
        elif not re.match(r"^[a-zA-Z\s\'\-]+$", clean_name):
            errors["name"] = "Name contains invalid characters."
        else:
            sanitized_data["name"] = html.escape(clean_name)

    # 2. Sanitize & Validate Email
    if email is None or not isinstance(email, str):
        errors["email"] = "Email must be a valid string."
    else:
        clean_email = email.strip().lower()
        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not clean_email:
            errors["email"] = "Email cannot be empty."
        elif len(clean_email) > 254:
            errors["email"] = "Email address is too long."
        elif not re.match(email_pattern, clean_email):
            errors["email"] = "Invalid email address format."
        else:
            sanitized_data["email"] = clean_email

    # 3. Sanitize & Validate Age
    try:
        clean_age = int(age)
        if clean_age < 13 or clean_age > 120:
            errors["age"] = "Age must be between 13 and 120."
        else:
            sanitized_data["age"] = clean_age
    except (ValueError, TypeError):
        errors["age"] = "Age must be a valid integer."

    # Return Result
    if errors:
        return False, errors

    return True, sanitized_data
