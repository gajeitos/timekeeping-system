from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime
from decimal import Decimal


class ClockInRequest(BaseModel):
    qr_code_data: str
    latitude: float
    longitude: float
    timestamp: datetime
    
    @validator('latitude')
    def validate_latitude(cls, v):
        if not -90 <= v <= 90:
            raise ValueError('Latitude must be between -90 and 90')
        return v
    
    @validator('longitude')
    def validate_longitude(cls, v):
        if not -180 <= v <= 180:
            raise ValueError('Longitude must be between -180 and 180')
        return v


class ClockOutRequest(BaseModel):
    qr_code_data: str
    latitude: float
    longitude: float
    timestamp: datetime
    notes: Optional[str] = None


class LocationInfo(BaseModel):
    id: int
    name: str
    
    class Config:
        from_attributes = True


class UserInfo(BaseModel):
    id: int
    first_name: str
    last_name: str
    
    class Config:
        from_attributes = True


class TimeEntryResponse(BaseModel):
    id: int
    user_id: int
    location_id: int
    clock_in_time: datetime
    clock_out_time: Optional[datetime] = None
    total_hours: Optional[Decimal] = None
    notes: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class TimeEntryDetailResponse(TimeEntryResponse):
    user: UserInfo
    location: LocationInfo
    clock_in_latitude: float
    clock_in_longitude: float
    clock_out_latitude: Optional[float] = None
    clock_out_longitude: Optional[float] = None


class ClockInResponse(BaseModel):
    id: int
    user_id: int
    location: LocationInfo
    clock_in_time: datetime
    status: str = "clocked_in"


class ClockOutResponse(BaseModel):
    id: int
    clock_in_time: datetime
    clock_out_time: datetime
    total_hours: Decimal
    status: str = "clocked_out"


class CurrentTimeEntryResponse(BaseModel):
    id: int
    location: LocationInfo
    clock_in_time: datetime
    status: str = "clocked_in"


class TimeEntriesListResponse(BaseModel):
    entries: list[TimeEntryDetailResponse]
    total: int
    page: int
    limit: int
