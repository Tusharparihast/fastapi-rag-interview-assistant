
import re

from sqlalchemy.orm import Session

from app.db.models.interview_booking import InterviewBooking
from app.schemas.booking import BookingDetails
from app.services.generation import extract_booking_details
from app.services.memory import (
    clear_booking_draft,
    get_booking_draft,
    save_booking_draft,
    get_booking_status,
    save_booking_status,
)


BOOKING_FIELDS = {
    "candidate_name": "your full name",
    "candidate_email": "your email address",
    "interview_date": "the date of the interview (YYYY-MM-DD)",
    "interview_time": "the time of the interview (HH:MM)",
}


def merge_booking_details(
    existing: dict,
    extracted: dict,
) -> dict:
    merged = existing.copy()

    for field in BOOKING_FIELDS:
        value = extracted.get(field)

        if value is not None:
            merged[field] = value

    return merged


def get_missing_fields(details: dict) -> list[str]:
    return [
        label
        for field, label in BOOKING_FIELDS.items()
        if not details.get(field)
    ]


def validate_booking_details(details: dict) -> BookingDetails:
    return BookingDetails.model_validate(details)


def process_booking_message(
    session_id: str,
    message: str,
    history: list[dict[str, str]],
) -> dict:
    existing = get_booking_draft(session_id) or {}
    extracted = extract_booking_details(message, history)

    details = merge_booking_details(existing, extracted)
    save_booking_draft(session_id, details)

    missing = get_missing_fields(details)

    if missing:
        save_booking_status(session_id, "collecting")

        return {
            "status": "collecting",
            "message": "I still need " + ", ".join(missing) + ".",
            "booking": None,
        }

    validated = validate_booking_details(details)
    save_booking_status(session_id, "awaiting_confirmation")

    return {
        "status": "awaiting_confirmation",
        "message": (
            "Please confirm the following information:\n\n"
            f"Name: {validated.candidate_name}\n"
            f"Email: {validated.candidate_email}\n"
            f"Date: {validated.interview_date}\n"
            f"Time: {validated.interview_time}\n\n"
            "Would you like to confirm this booking?"
        ),
        "booking": validated,
    }


def create_booking(
    db: Session,
    session_id: str,
    details: BookingDetails,
) -> InterviewBooking:
    booking = InterviewBooking(
        candidate_name=details.candidate_name,
        candidate_email=str(details.candidate_email),
        interview_date=details.interview_date,
        interview_time=details.interview_time,
    )

    try:
        db.add(booking)
        db.commit()
        db.refresh(booking)

        clear_booking_draft(session_id)

        return booking

    except Exception:
        db.rollback()
        raise


def process_booking_confirmation(
    db: Session,
    session_id: str,
    message: str,
) -> dict:
    response = re.sub(
        r"[^a-zA-Z\s]",
        "",
        message.strip().lower(),
    )

    affirmative_responses = {
        "yes",
        "yes please",
        "confirm",
        "confirmed",
        "i confirm",
        "yes i confirm",
        "yes i confirm the booking",
        "confirm the booking",
    }

    negative_responses = {
        "no",
        "no thanks",
        "no cancel the booking",
        "cancel",
        "cancel booking",
        "cancel the booking",
        "i want to cancel",
    }

    if response in affirmative_responses:
        if get_booking_status(session_id) != "awaiting_confirmation":
            return {
                "status": "not_found",
                "message": "There is no pending booking to confirm.",
                "booking": None,
            }

        draft = get_booking_draft(session_id)

        if not draft:
            return {
                "status": "not_found",
                "message": "There is no pending booking to confirm.",
                "booking": None,
            }

        details = validate_booking_details(draft)

        booking = create_booking(
            db=db,
            session_id=session_id,
            details=details,
        )

        save_booking_status(session_id, "confirmed")

        return {
            "status": "confirmed",
            "message": (
                "Thank you! Your interview has been booked for "
                f"{booking.interview_date} at {booking.interview_time}."
            ),
            "booking": details,
        }

    if response in negative_responses:
        clear_booking_draft(session_id)
        save_booking_status(session_id, "cancelled")

        return {
            "status": "cancelled",
            "message": "Your booking has been cancelled.",
            "booking": None,
        }

    return {
        "status": "awaiting_confirmation",
        "message": (
            "Please respond with 'yes' to confirm or 'no' to cancel the booking."
        ),
        "booking": None,
    }
