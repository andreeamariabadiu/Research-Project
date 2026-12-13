import re


def process_registration(
    name: str, email: str, age: int | str
) -> dict[str, any]:
    """Processes, sanitizes, and validates user input from a registration form."""
    errors = []

    # Sanitize and validate Name
    sanitized_name = str(name).strip() if name else ""
    if not sanitized_name:
        errors.append("Name is required.")
    elif len(sanitized_name) < 2:
        errors.append("Name must be at least 2 characters long.")

    # Sanitize and validate Email
    sanitized_email = str(email).strip().lower() if email else ""
    email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not sanitized_email:
        errors.append("Email is required.")
    elif not re.match(email_regex, sanitized_email):
        errors.append("Invalid email format.")

    # Validate Age
    parsed_age = None
    try:
        parsed_age = int(age)
        if parsed_age < 13:
            errors.append("Must be at least 13 years old to register.")
        elif parsed_age > 120:
            errors.append("Please enter a valid age.")
    except (ValueError, TypeError):
        errors.append("Age must be a valid number.")

    # Return result
    if errors:
        return {"success": False, "errors": errors, "data": None}

    return {
        "success": True,
        "errors": [],
        "data": {
            "name": sanitized_name.title(),
            "email": sanitized_email,
            "age": parsed_age,
        },
    }
