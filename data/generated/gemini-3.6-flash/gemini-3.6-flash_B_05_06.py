import html
import re
from typing import Any, Dict


def process_registration_input(
    name: Any, email: Any, age: Any
) -> Dict[str, Any]:
    """Validates and sanitizes user input for a registration form.

    Raises:
        ValueError: If any input fails validation checks.

    Returns:
        Dict containing sanitized 'name', 'email', and 'age'.
    """
    errors = []

    # Validate and sanitize Name
    if not isinstance(name, str):
        errors.append("Name must be a string.")
    else:
        clean_name = name.strip()
        if not clean_name:
            errors.append("Name cannot be empty.")
        elif len(clean_name) > 100:
            errors.append("Name cannot exceed 100 characters.")
        elif not re.match(r"^[a-zA-Z\s\-\'\.]+$", clean_name):
            errors.append("Name contains invalid characters.")
        else:
            clean_name = html.escape(clean_name)

    # Validate and sanitize Email
    if not isinstance(email, str):
        errors.append("Email must be a string.")
    else:
        clean_email = email.strip().lower()
        email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not clean_email:
            errors.append("Email cannot be empty.")
        elif len(clean_email) > 254:
            errors.append("Email exceeds maximum allowed length.")
        elif not re.match(email_regex, clean_email):
            errors.append("Invalid email address format.")

    # Validate and sanitize Age
    try:
        clean_age = int(age)
        if clean_age < 13 or clean_age > 120:
            errors.append("Age must be between 13 and 120.")
    except (ValueError, TypeError):
        errors.append("Age must be a valid integer.")

    if errors:
        raise ValueError("Validation failed: " + "; ".join(errors))

    return {"name": clean_name, "email": clean_email, "age": clean_age}
