from datetime import datetime

MIN_YEAR = 2000
MAX_YEAR = 2100


def parse_id(text):
    """Return a positive int, or None if the text is not one."""
    try:
        value = int(text)
    except ValueError:
        return None
    if value > 0:
        return value
    return None


def parse_date(text):
    """Return a date from 'YYYY-MM-DD', or None if it is invalid or unrealistic."""
    try:
        parsed = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return None
    if parsed.year < MIN_YEAR or parsed.year > MAX_YEAR:
        return None
    return parsed


def validate_stay(form, db, exclude_stay_id=0):
    """Validate the stay form.

    Returns (errors, raw, parsed):
      errors - list of messages for the user (empty if everything is valid)
      raw    - the text the user typed, used to refill the form
      parsed - the cleaned values (ints and dates), only valid if errors is empty
    """
    errors = []
    raw = {
        "pet_id": form.get("pet_id", "").strip(),
        "room_id": form.get("room_id", "").strip(),
        "check_in": form.get("check_in", "").strip(),
        "check_out": form.get("check_out", "").strip(),
    }

    pet_id = None
    if not raw["pet_id"]:
        errors.append("Pet is required.")
    else:
        pet_id = parse_id(raw["pet_id"])
        if pet_id is None or not db.pet_exists(pet_id):
            errors.append("Choose an existing pet.")
            pet_id = None

    room_id = None
    if not raw["room_id"]:
        errors.append("Room is required.")
    else:
        room_id = parse_id(raw["room_id"])
        if room_id is None or not db.room_exists(room_id):
            errors.append("Choose an existing room.")
            room_id = None

    check_in = None
    if not raw["check_in"]:
        errors.append("Check-in date is required.")
    else:
        check_in = parse_date(raw["check_in"])
        if check_in is None:
            errors.append("Check-in must be a valid date (YYYY-MM-DD, years 2000-2100).")

    check_out = None
    if not raw["check_out"]:
        errors.append("Check-out date is required.")
    else:
        check_out = parse_date(raw["check_out"])
        if check_out is None:
            errors.append("Check-out must be a valid date (YYYY-MM-DD, years 2000-2100).")

    if check_in and check_out and check_out < check_in:
        errors.append("Check-out cannot be before check-in.")

    if not errors and db.has_overlap(room_id, check_in, check_out, exclude_stay_id):
        errors.append("The room is already booked for part of that period.")

    parsed = {
        "pet_id": pet_id,
        "room_id": room_id,
        "check_in": check_in,
        "check_out": check_out,
    }
    return errors, raw, parsed
