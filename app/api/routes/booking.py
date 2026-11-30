
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.booking import BookingRequest, BookingResponse
from app.services.booking import (
    process_booking_message,
    process_booking_confirmation,
)
from app.services.memory import (
    get_booking_status,
    get_chat_history,
    save_booking_status,
)

router = APIRouter()


@router.post("/", response_model=BookingResponse)
def handle_booking(
    request: BookingRequest,
    db: Session = Depends(get_db),
) -> BookingResponse:
    try:
        status = get_booking_status(request.session_id)

        if status == "confirmed":
            result = {
                "status": "confirmed",
                "message": "This interview booking has already been confirmed.",
                "booking": None,
            }

        elif status == "cancelled":
            result = {
                "status": "cancelled",
                "message": "The previous booking was cancelled. Start a new booking with your details.",
                "booking": None,
            }

        elif status == "awaiting_confirmation":
            result = process_booking_confirmation(
                db=db,
                session_id=request.session_id,
                message=request.message,
            )

        else:
            history = get_chat_history(request.session_id)

            result = process_booking_message(
                session_id=request.session_id,
                message=request.message,
                history=history,
            )

        return BookingResponse(**result)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing the booking.",
        ) from exc
