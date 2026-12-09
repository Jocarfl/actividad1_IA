import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class BookingStatus(str, Enum):
    CONFIRMED = "confirmado"
    CANCELLED = "cancelado"


class Service(BaseModel):
    id: int
    name: str
    description: str = ""
    price: float = Field(..., ge=0)
    duration_minutes: int = Field(..., gt=0)
    active: bool = True


class WorkingHours(BaseModel):
    id: int
    day_of_week: int = Field(..., ge=0, le=6)  # 0=Lunes ... 6=Domingo
    morning_open: Optional[str] = None         # Formato "HH:MM"
    morning_close: Optional[str] = None
    afternoon_open: Optional[str] = None
    afternoon_close: Optional[str] = None
    is_closed: bool = False


class BookingCreate(BaseModel):
    service_id: int = Field(..., gt=0)
    customer_name: str = Field(..., min_length=2, max_length=100)
    customer_phone: str = Field(..., min_length=6, max_length=20)
    date: datetime.date
    start_time: str = Field(..., pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    notes: Optional[str] = Field(default=None, max_length=300)


class Booking(BaseModel):
    id: int
    booking_code: str
    service_id: int
    customer_name: str
    customer_phone: str
    date: datetime.date
    start_time: str
    end_time: str
    status: BookingStatus
    notes: Optional[str] = None
    created_at: str