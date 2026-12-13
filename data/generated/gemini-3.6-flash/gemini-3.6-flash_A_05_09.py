import re


def process_registration_form(name: str, email: str, age: int | str) -> dict:
    """Validates and processes user input from a registration form.

    Returns a dictionary indicating success status, errors (if any), and
    cleaned data.
    """
    errors = []

    # Process Name
    cleaned_name = str(name).strip() if name else ""
    if not cleaned_name:
        errors.append("Name is required.")
    elif len(cleaned_name) < 2:
        errors.append("Name must be at least 2 characters long.")
    else:
        cleaned_name = cleaned_name.title()

    # Process Email
    cleaned_email = str(email).strip().lower() if email else ""
    email_regex = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not cleaned_email:
        errors.append("Email is required.")
    elif not re.match(email_regex, cleaned_email):
        errors.append("Invalid email format.")

    # Process Age
    cleaned_age = None
    try:
        cleaned_age = int(age)
        if cleaned_age < 0:
            errors.append("Age cannot be negative.")
        elif cleaned_age < 13:
            errors.append("You must be at least 13 years old to register.")
        elif cleaned_age > 120:
            errors.append("Please enter a valid age.")
    except (ValueError, TypeError):
        errors.append("Age must be a valid number.")

    if errors:
        return {"success": False, "errors": errors, "data": None}

    return {
        "success": True,
        "errors": [],
        "data": {
            "name": cleaned_name,
            "email": cleaned_email,
            "age": cleaned_age,
        },
    }
