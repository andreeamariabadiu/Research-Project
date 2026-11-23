import re


def process_registration(name: str, email: str, age: str | int) -> dict:
    """Processes and validates user input from a registration form.

    Returns a dictionary indicating success status and sanitized data or error
    messages.
    """
    errors = []

    # Validate Name
    if not isinstance(name, str) or not name.strip():
        errors.append("Name cannot be empty.")
    else:
        clean_name = name.strip().title()

    # Validate Email
    email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    if not isinstance(email, str) or not re.match(email_regex, email.strip()):
        errors.append("Invalid email address format.")
    else:
        clean_email = email.strip().lower()

    # Validate Age
    try:
        clean_age = int(age)
        if clean_age < 13:
            errors.append("You must be at least 13 years old to register.")
        elif clean_age > 120:
            errors.append("Please enter a valid age.")
    except (ValueError, TypeError):
        errors.append("Age must be a valid integer.")

    if errors:
        return {"success": False, "errors": errors}

    return {
        "success": True,
        "data": {
            "name": clean_name,
            "email": clean_email,
            "age": clean_age,
        },
    }
