import re
from typing import Any, Dict


def process_registration(name: Any, email: Any, age: Any) -> Dict[str, Any]:
    """Validates and sanitizes registration form input (name, email, age).

    Returns sanitized dictionary if valid, or raises ValueError with error
    details.
    """
    errors = []
    sanitized_data = {}

    # 1. Sanitize & Validate Name
    if name is None:
        errors.append("Name is required.")
    else:
        sanitized_name = str(name).strip()
        sanitized_name = re.sub(r"\s+", " ", sanitized_name)

        if not sanitized_name:
            errors.append("Name cannot be empty.")
        elif not (2 <= len(sanitized_name) <= 50):
            errors.append("Name must be between 2 and 50 characters.")
        elif not re.match(r"^[A-Za-z\s'\-]+$", sanitized_name):
            errors.append("Name contains invalid characters.")
        else:
            sanitized_data["name"] = sanitized_name

    # 2. Sanitize & Validate Email
    if email is None:
        errors.append("Email is required.")
    else:
        sanitized_email = str(email).strip().lower()
        email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

        if not sanitized_email:
            errors.append("Email cannot be empty.")
        elif len(sanitized_email) > 254:
            errors.append("Email address is too long.")
        elif not re.match(email_regex, sanitized_email):
            errors.append("Invalid email format.")
        else:
            sanitized_data["email"] = sanitized_email

    # 3. Sanitize & Validate Age
    try:
        if age is None or (isinstance(age, str) and not age.strip()):
            errors.append("Age is required.")
        else:
            sanitized_age = int(str(age).strip())
            if not (13 <= sanitized_age <= 120):
                errors.append("Age must be between 13 and 120.")
            else:
                sanitized_data["age"] = sanitized_age
    except (ValueError, TypeError):
        errors.append("Age must be a valid integer.")

    if errors:
        raise ValueError("Validation failed: " + "; ".join(errors))

    return sanitized_data
