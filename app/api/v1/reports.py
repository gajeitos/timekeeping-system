from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import date, datetime
from decimal import Decimal
from app.database import get_db
from app.models.user import User
from app.models.time_entry import TimeEntry
from app.models.location import Location
from app.api.deps import get_current_active_user
from pydantic import BaseModel

router = APIRouter(prefix="/reports", tags=["Reports"])


class LocationSummary(BaseModel):
    location_name: str
    hours: Decimal


class ReportSummaryResponse(BaseModel):
    user_id: int
    user_name: str
    period: dict
    total_hours: Decimal
    total_days_worked: int
    average_hours_per_day: Decimal
    entries_by_location: list[LocationSummary]


@router.get("/summary", response_model=ReportSummaryResponse)
def get_time_summary(
    user_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get time entry summary report
    Regular users can only see their own summary
    Admins can see any user's summary
    """
    # Determine which user's data to retrieve
    target_user_id = user_id if current_user.role.value == "admin" and user_id else current_user.id
    
    # Get target user
    target_user = db.query(User).filter(User.id == target_user_id).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Build query
    query = db.query(TimeEntry).filter(
        TimeEntry.user_id == target_user_id,
        TimeEntry.clock_out_time.isnot(None)  # Only completed entries
    )
    
    # Apply date filters
    if start_date:
        query = query.filter(TimeEntry.clock_in_time >= datetime.combine(start_date, datetime.min.time()))
    
    if end_date:
        query = query.filter(TimeEntry.clock_in_time <= datetime.combine(end_date, datetime.max.time()))
    
    # Get all entries
    entries = query.all()
    
    if not entries:
        # Return empty summary
        return ReportSummaryResponse(
            user_id=target_user_id,
            user_name=f"{target_user.first_name} {target_user.last_name}",
            period={
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None
            },
            total_hours=Decimal("0.00"),
            total_days_worked=0,
            average_hours_per_day=Decimal("0.00"),
            entries_by_location=[]
        )
    
    # Calculate total hours
    total_hours = sum(entry.total_hours for entry in entries if entry.total_hours)
    
    # Calculate unique days worked
    unique_dates = set(entry.clock_in_time.date() for entry in entries)
    total_days_worked = len(unique_dates)
    
    # Calculate average hours per day
    average_hours = total_hours / total_days_worked if total_days_worked > 0 else Decimal("0.00")
    
    # Group by location
    location_hours = {}
    for entry in entries:
        location_name = entry.location.name
        if location_name not in location_hours:
            location_hours[location_name] = Decimal("0.00")
        if entry.total_hours:
            location_hours[location_name] += entry.total_hours
    
    entries_by_location = [
        LocationSummary(location_name=name, hours=hours)
        for name, hours in location_hours.items()
    ]
    
    # Sort by hours descending
    entries_by_location.sort(key=lambda x: x.hours, reverse=True)
    
    return ReportSummaryResponse(
        user_id=target_user_id,
        user_name=f"{target_user.first_name} {target_user.last_name}",
        period={
            "start_date": start_date.isoformat() if start_date else None,
            "end_date": end_date.isoformat() if end_date else None
        },
        total_hours=round(total_hours, 2),
        total_days_worked=total_days_worked,
        average_hours_per_day=round(average_hours, 2),
        entries_by_location=entries_by_location
    )
