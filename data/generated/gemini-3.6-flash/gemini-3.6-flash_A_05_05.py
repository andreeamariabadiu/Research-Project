import re


def process_registration(name: str, email: str, age: int | str) -> dict:
    """Processes and validates user input from a registration form.

    Returns a dictionary indicating success status, sanitized data, or error
    messages.
    """
    errors = []

    # Clean inputs
    cleaned_name = str(name).strip() if name else ""
    cleaned_email = str(email).strip().lower() if email else ""

    # Validate Name
    if not cleaned_name:
        errors.append("Name is required.")
    elif len(cleaned_name) < 2:
        errors.append("Name must be at least 2 characters long.")

    # Validate Email
    email_pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    if not cleaned_email:
        errors.append("Email is required.")
    elif not re.match(email_pattern, cleaned_email):
        errors.append("Invalid email address format.")

    # Validate Age
    cleaned_age = None
    try:
        cleaned_age = int(age)
        if cleaned_age < 13:
            errors.append("You must be at least 13 years old to register.")
        elif cleaned_age > 120:
            errors.append("Please enter a valid age.")
    except (ValueError, TypeError):
        errors.append("Age must be a valid number.")

    # Return result
    if errors:
        return {"success": False, "errors": errors}

    return {
        "success": True,
        "data": {
            "name": cleaned_name,
            "email": cleaned_email,
            "age": cleaned_age,
        },
    }
