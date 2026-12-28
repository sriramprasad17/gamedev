import re

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
VALID_OPTIONS = {"A", "B", "C", "D"}
VALID_EXPERIENCE = {"complete_beginner", "some_programming", "basic_gamedev"}
VALID_DIFFICULTY = {"beginner", "easy", "intermediate"}
VALID_Q_DIFFICULTY = {"easy", "medium"}
VALID_ASSESSMENT_TYPES = {"pre", "post"}


def is_valid_email(email: str) -> bool:
    if not email or not isinstance(email, str):
        return False
    return bool(EMAIL_REGEX.match(email.strip()))


def validate_password(password: str):
    if not password or not isinstance(password, str):
        return "Password is required."
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return "Password must include at least one letter and one number."
    return None


def validate_rating(value, field_name="Rating"):
    if value is None:
        return f"{field_name} is required."
    try:
        num = int(value)
    except (TypeError, ValueError):
        return f"{field_name} must be an integer between 1 and 5."
    if num < 1 or num > 5:
        return f"{field_name} must be between 1 and 5."
    return None


def require_fields(data: dict, fields: list):
    missing = []
    for field in fields:
        val = data.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
    if missing:
        return f"Missing required fields: {', '.join(missing)}"
    return None
