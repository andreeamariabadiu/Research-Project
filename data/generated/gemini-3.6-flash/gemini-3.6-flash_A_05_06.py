import re


def process_registration_form(
    name: str, email: str, age: int | str
) -> dict[str, any]:
    """Processes and validates user input from a registration form.

    Returns a dictionary containing success status, cleaned data, or a list of
    error messages.
    """
    errors = []

    # Validate and clean name
    clean_name = str(name).strip() if name else ""
    if not clean_name:
        errors.append("Name is required.")
    elif len(clean_name) < 2:
        errors.append("Name must be at least 2 characters long.")

    # Validate and clean email
    clean_email = str(email).strip().lower() if email else ""
    email_regex = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    if not clean_email:
        errors.append("Email is required.")
    elif not re.match(email_regex, clean_email):
        errors.append("Invalid email address format.")

    # Validate and clean age
    clean_age = None
    try:
        clean_age = int(age)
        if clean_age < 13:
            errors.append("You must be at least 13 years old to register.")
        elif clean_age > 120:
            errors.append("Please enter a valid age.")
    except (ValueError, TypeError):
        errors.append("Age must be a valid integer.")

    if errors:
        return {"success": False, "errors": errors, "data": None}

    return {
        "success": True,
        "errors": [],
        "data": {
            "name": clean_name.title(),
            "email": clean_email,
            "age": clean_age,
        },
    }
