from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional
from datetime import datetime, date
from decimal import Decimal
from app.database import get_db
from app.models.user import User
from app.models.location import Location
from app.models.time_entry import TimeEntry
from app.schemas.time_entry import (
    ClockInRequest, ClockOutRequest, ClockInResponse, ClockOutResponse,
    CurrentTimeEntryResponse, TimeEntriesListResponse, TimeEntryDetailResponse,
    LocationInfo
)
from app.api.deps import get_current_active_user, get_current_admin_user, create_audit_log
from app.services.qr_service import QRService
from app.services.geolocation_service import GeolocationService

router = APIRouter(prefix="/time-entries", tags=["Time Entries"])


@router.post("/clock-in", response_model=ClockInResponse, status_code=status.HTTP_201_CREATED)
def clock_in(
    clock_in_data: ClockInRequest,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Clock in at a location using QR code
    """
    # Check if user already has an active time entry
    existing_entry = db.query(TimeEntry).filter(
        TimeEntry.user_id == current_user.id,
        TimeEntry.clock_out_time.is_(None)
    ).first()
    
    if existing_entry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You are already clocked in. Please clock out first."
        )
    
    # Validate and decrypt QR code
    try:
        qr_payload = QRService.validate_qr_code_data(clock_in_data.qr_code_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    location_id = qr_payload["location_id"]
    
    # Get location
    location = db.query(Location).filter(
        Location.id == location_id,
        Location.is_active == True
    ).first()
    
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found or inactive"
        )
    
    # Validate coordinates
    if not GeolocationService.validate_coordinates(
        clock_in_data.latitude, 
        clock_in_data.longitude
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid GPS coordinates"
        )
    
    # Validate user is at the location
    is_valid, distance = GeolocationService.validate_location(
        user_lat=clock_in_data.latitude,
        user_lon=clock_in_data.longitude,
        location_lat=float(location.latitude),
        location_lon=float(location.longitude),
        allowed_radius=location.radius_meters
    )
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"You are not at the location. Distance: {distance:.2f} meters"
        )
    
    # Create time entry
    time_entry = TimeEntry(
        user_id=current_user.id,
        location_id=location_id,
        clock_in_time=clock_in_data.timestamp,
        clock_in_latitude=clock_in_data.latitude,
        clock_in_longitude=clock_in_data.longitude
    )
    
    db.add(time_entry)
    db.commit()
    db.refresh(time_entry)
    
    # Create audit log
    create_audit_log(
        db=db,
        user_id=current_user.id,
        action="CLOCK_IN",
        entity_type="time_entry",
        entity_id=time_entry.id,
        details={
            "location_id": location_id,
            "location_name": location.name,
            "distance_meters": round(distance, 2)
        },
        request=request
    )
    
    return ClockInResponse(
        id=time_entry.id,
        user_id=current_user.id,
        location=LocationInfo(id=location.id, name=location.name),
        clock_in_time=time_entry.clock_in_time
    )


@router.post("/clock-out", response_model=ClockOutResponse)
def clock_out(
    clock_out_data: ClockOutRequest,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Clock out from current active time entry using QR code
    """
    # Get active time entry
    time_entry = db.query(TimeEntry).filter(
        TimeEntry.user_id == current_user.id,
        TimeEntry.clock_out_time.is_(None)
    ).first()
    
    if not time_entry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active clock-in found"
        )
    
    # Validate and decrypt QR code
    try:
        qr_payload = QRService.validate_qr_code_data(clock_out_data.qr_code_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    location_id = qr_payload["location_id"]
    
    # Verify it's the same location
    if location_id != time_entry.location_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must clock out at the same location where you clocked in"
        )
    
    # Get location
    location = db.query(Location).filter(Location.id == location_id).first()
    
    # Validate coordinates
    if not GeolocationService.validate_coordinates(
        clock_out_data.latitude, 
        clock_out_data.longitude
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid GPS coordinates"
        )
    
    # Validate user is at the location
    is_valid, distance = GeolocationService.validate_location(
        user_lat=clock_out_data.latitude,
        user_lon=clock_out_data.longitude,
        location_lat=float(location.latitude),
        location_lon=float(location.longitude),
        allowed_radius=location.radius_meters
    )
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"You are not at the location. Distance: {distance:.2f} meters"
        )
    
    # Calculate total hours
    time_diff = clock_out_data.timestamp - time_entry.clock_in_time
    total_hours = Decimal(str(round(time_diff.total_seconds() / 3600, 2)))
    
    # Update time entry
    time_entry.clock_out_time = clock_out_data.timestamp
    time_entry.clock_out_latitude = clock_out_data.latitude
    time_entry.clock_out_longitude = clock_out_data.longitude
    time_entry.total_hours = total_hours
    time_entry.notes = clock_out_data.notes
    
    db.commit()
    db.refresh(time_entry)
    
    # Create audit log
    create_audit_log(
        db=db,
        user_id=current_user.id,
        action="CLOCK_OUT",
        entity_type="time_entry",
        entity_id=time_entry.id,
        details={
            "location_id": location_id,
            "location_name": location.name,
            "total_hours": float(total_hours),
            "distance_meters": round(distance, 2)
        },
        request=request
    )
    
    return ClockOutResponse(
        id=time_entry.id,
        clock_in_time=time_entry.clock_in_time,
        clock_out_time=time_entry.clock_out_time,
        total_hours=total_hours
    )


@router.get("/current", response_model=CurrentTimeEntryResponse)
def get_current_time_entry(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get current active time entry for the logged-in user
    """
    time_entry = db.query(TimeEntry).filter(
        TimeEntry.user_id == current_user.id,
        TimeEntry.clock_out_time.is_(None)
    ).first()
    
    if not time_entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active clock-in found"
        )
    
    location = db.query(Location).filter(Location.id == time_entry.location_id).first()
    
    return CurrentTimeEntryResponse(
        id=time_entry.id,
        location=LocationInfo(id=location.id, name=location.name),
        clock_in_time=time_entry.clock_in_time
    )


@router.get("", response_model=TimeEntriesListResponse)
def list_time_entries(
    user_id: Optional[int] = None,
    location_id: Optional[int] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get list of time entries
    Regular users can only see their own entries
    Admins can see all entries and filter by user_id
    """
    query = db.query(TimeEntry)
    
    # Regular users can only see their own entries
    if current_user.role.value != "admin":
        query = query.filter(TimeEntry.user_id == current_user.id)
    elif user_id:
        # Admin filtering by specific user
        query = query.filter(TimeEntry.user_id == user_id)
    
    # Apply filters
    if location_id:
        query = query.filter(TimeEntry.location_id == location_id)
    
    if start_date:
        query = query.filter(TimeEntry.clock_in_time >= datetime.combine(start_date, datetime.min.time()))
    
    if end_date:
        query = query.filter(TimeEntry.clock_in_time <= datetime.combine(end_date, datetime.max.time()))
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    offset = (page - 1) * limit
    time_entries = query.order_by(TimeEntry.clock_in_time.desc()).offset(offset).limit(limit).all()
    
    # Format response with related data
    entries_response = []
    for entry in time_entries:
        entries_response.append(TimeEntryDetailResponse(
            id=entry.id,
            user_id=entry.user_id,
            location_id=entry.location_id,
            clock_in_time=entry.clock_in_time,
            clock_out_time=entry.clock_out_time,
            total_hours=entry.total_hours,
            notes=entry.notes,
            created_at=entry.created_at,
            user={
                "id": entry.user.id,
                "first_name": entry.user.first_name,
                "last_name": entry.user.last_name
            },
            location={
                "id": entry.location.id,
                "name": entry.location.name
            },
            clock_in_latitude=float(entry.clock_in_latitude),
            clock_in_longitude=float(entry.clock_in_longitude),
            clock_out_latitude=float(entry.clock_out_latitude) if entry.clock_out_latitude else None,
            clock_out_longitude=float(entry.clock_out_longitude) if entry.clock_out_longitude else None
        ))
    
    return TimeEntriesListResponse(
        entries=entries_response,
        total=total,
        page=page,
        limit=limit
    )


@router.get("/{entry_id}", response_model=TimeEntryDetailResponse)
def get_time_entry(
    entry_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get time entry by ID
    Regular users can only see their own entries
    """
    query = db.query(TimeEntry).filter(TimeEntry.id == entry_id)
    
    # Regular users can only see their own entries
    if current_user.role.value != "admin":
        query = query.filter(TimeEntry.user_id == current_user.id)
    
    time_entry = query.first()
    
    if not time_entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Time entry not found"
        )
    
    return TimeEntryDetailResponse(
        id=time_entry.id,
        user_id=time_entry.user_id,
        location_id=time_entry.location_id,
        clock_in_time=time_entry.clock_in_time,
        clock_out_time=time_entry.clock_out_time,
        total_hours=time_entry.total_hours,
        notes=time_entry.notes,
        created_at=time_entry.created_at,
        user={
            "id": time_entry.user.id,
            "first_name": time_entry.user.first_name,
            "last_name": time_entry.user.last_name
        },
        location={
            "id": time_entry.location.id,
            "name": time_entry.location.name
        },
        clock_in_latitude=float(time_entry.clock_in_latitude),
        clock_in_longitude=float(time_entry.clock_in_longitude),
        clock_out_latitude=float(time_entry.clock_out_latitude) if time_entry.clock_out_latitude else None,
        clock_out_longitude=float(time_entry.clock_out_longitude) if time_entry.clock_out_longitude else None
    )
