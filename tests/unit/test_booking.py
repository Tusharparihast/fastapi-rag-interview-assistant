from unittest.mock import MagicMock, patch

from app.services.booking import process_booking_confirmation
from app.services.booking import (
    merge_booking_details,
    get_missing_fields,
    validate_booking_details,
)


def test_merge_booking_details():
    existing = {
        "candidate_name": "Bibek",
        "candidate_email": "bibek@example.com",
    }

    extracted = {
        "candidate_name": None,
        "candidate_email": None,
        "interview_date": "2026-12-01",
        "interview_time": "10:00",
    }

    result = merge_booking_details(existing, extracted)

    assert result["candidate_name"] == "Bibek"
    assert result["candidate_email"] == "bibek@example.com"
    assert result["interview_date"] == "2026-12-01"
    assert result["interview_time"] == "10:00"


def test_get_missing_fields():
    details = {
        "candidate_name": "Bibek",
        "candidate_email": "bibek@example.com",
    }

    missing = get_missing_fields(details)

    assert missing == [
        "the date of the interview (YYYY-MM-DD)",
        "the time of the interview (HH:MM)",
    ]


def test_get_missing_fields_returns_empty_list():
    details = {
        "candidate_name": "Bibek",
        "candidate_email": "bibek@example.com",
        "interview_date": "2026-12-01",
        "interview_time": "10:00",
    }

    assert get_missing_fields(details) == []


def test_validate_booking_details():
    details = {
        "candidate_name": "Bibek",
        "candidate_email": "bibek@example.com",
        "interview_date": "2026-12-01",
        "interview_time": "10:00",
    }

    booking = validate_booking_details(details)

    assert booking.candidate_name == "Bibek"
    assert str(booking.candidate_email) == "bibek@example.com"
    assert str(booking.interview_date) == "2026-12-01"
    assert str(booking.interview_time) == "10:00:00"


def test_confirmation_rejects_missing_booking():
    with patch(
        "app.services.booking.get_booking_status",
        return_value="confirmed",
    ):
        result = process_booking_confirmation(
            db=MagicMock(),
            session_id="test-session",
            message="Yes",
        )

    assert result["status"] == "not_found"
    assert result["booking"] is None


def test_confirmation_rejects_missing_draft():
    with (
        patch(
            "app.services.booking.get_booking_status",
            return_value="awaiting_confirmation",
        ),
        patch(
            "app.services.booking.get_booking_draft",
            return_value=None,
        ),
    ):
        result = process_booking_confirmation(
            db=MagicMock(),
            session_id="test-session",
            message="Yes",
        )

    assert result["status"] == "not_found"
    assert result["booking"] is None



def test_successful_booking_confirmation():
    draft = {
        "candidate_name": "Bibek",
        "candidate_email": "bibek@example.com",
        "interview_date": "2026-12-01",
        "interview_time": "10:00",
    }

    booking = MagicMock()
    booking.interview_date = "2026-12-01"
    booking.interview_time = "10:00"

    with (
        patch(
            "app.services.booking.get_booking_status",
            return_value="awaiting_confirmation",
        ),
        patch(
            "app.services.booking.get_booking_draft",
            return_value=draft,
        ),
        patch(
            "app.services.booking.create_booking",
            return_value=booking,
        ) as create_mock,
        patch("app.services.booking.save_booking_status") as status_mock,
    ):
        result = process_booking_confirmation(
            db=MagicMock(),
            session_id="test-session",
            message="Yes, I confirm!",
        )

    assert result["status"] == "confirmed"
    create_mock.assert_called_once()
    status_mock.assert_called_once_with("test-session", "confirmed")


def test_booking_cancellation():
    with (
        patch("app.services.booking.clear_booking_draft") as clear_mock,
        patch("app.services.booking.save_booking_status") as status_mock,
    ):
        result = process_booking_confirmation(
            db=MagicMock(),
            session_id="test-session",
            message="No, cancel the booking.",
        )

    assert result["status"] == "cancelled"
    clear_mock.assert_called_once_with("test-session")
    status_mock.assert_called_once_with("test-session", "cancelled")
