import html
import re


def process_registration_form(name: str, email: str, age: str | int) -> dict:
    """Validates and sanitizes registration form input (name, email, age).

    Returns a dictionary with 'success' state, sanitized 'data', or a list of
    'errors'.
    """
    errors = []
    sanitized_data = {}

    # --- Sanitize & Validate Name ---
    if not isinstance(name, str):
        errors.append("Name must be a string.")
    else:
        # Remove extra whitespace and convert HTML special characters
        clean_name = html.escape(name.strip())
        if not clean_name:
            errors.append("Name cannot be empty.")
        elif len(clean_name) < 2 or len(clean_name) > 50:
            errors.append("Name must be between 2 and 50 characters.")
        elif not re.match(r"^[a-zA-Z\s\-']+$", clean_name):
            errors.append(
                "Name can only contain letters, spaces, hyphens, and apostrophes."
            )
        else:
            sanitized_data["name"] = clean_name

    # --- Sanitize & Validate Email ---
    if not isinstance(email, str):
        errors.append("Email must be a string.")
    else:
        clean_email = email.strip().lower()
        # Basic RFC 5322 compliant regex for standard email validation
        email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not clean_email:
            errors.append("Email cannot be empty.")
        elif len(clean_email) > 254:
            errors.append("Email address is too long.")
        elif not re.match(email_regex, clean_email):
            errors.append("Invalid email format.")
        else:
            sanitized_data["email"] = clean_email

    # --- Sanitize & Validate Age ---
    try:
        clean_age = int(str(age).strip())
        if clean_age < 13 or clean_age > 120:
            errors.append("Age must be between 13 and 120.")
        else:
            sanitized_data["age"] = clean_age
    except (ValueError, TypeError):
        errors.append("Age must be a valid integer.")

    # --- Final Result ---
    if errors:
        return {"success": False, "errors": errors}

    return {"success": True, "data": sanitized_data}
