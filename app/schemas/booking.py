from datetime import date, time

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class BookingDetails(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    candidate_name: str = Field(min_length=2, max_length=100)
    candidate_email: EmailStr
    interview_date: date
    interview_time: time


class BookingRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128)
    message: str = Field(min_length=1)


class BookingResponse(BaseModel):
    message: str
    booking: BookingDetails | None = None
    status: str