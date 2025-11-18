from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.models.location import Location
from app.schemas.location import LocationCreate, LocationUpdate, LocationResponse, LocationsListResponse
from app.api.deps import get_current_admin_user, create_audit_log
from app.services.geolocation_service import GeolocationService

router = APIRouter(prefix="/locations", tags=["Location Management"])


@router.get("", response_model=LocationsListResponse)
def list_locations(
    is_active: Optional[bool] = None,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get list of all locations (Admin only)
    """
    query = db.query(Location)
    
    if is_active is not None:
        query = query.filter(Location.is_active == is_active)
    
    locations = query.order_by(Location.name).all()
    
    return LocationsListResponse(locations=locations)


@router.post("", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
def create_location(
    location_data: LocationCreate,
    request: Request,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Create a new location (Admin only)
    """
    # Validate coordinates
    if not GeolocationService.validate_coordinates(
        location_data.latitude, 
        location_data.longitude
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid coordinates"
        )
    
    # Create new location
    new_location = Location(**location_data.model_dump())
    
    db.add(new_location)
    db.commit()
    db.refresh(new_location)
    
    # Create audit log
    create_audit_log(
        db=db,
        user_id=current_user.id,
        action="LOCATION_CREATED",
        entity_type="location",
        entity_id=new_location.id,
        details={"name": new_location.name},
        request=request
    )
    
    return new_location


@router.get("/{location_id}", response_model=LocationResponse)
def get_location(
    location_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get location by ID (Admin only)
    """
    location = db.query(Location).filter(Location.id == location_id).first()
    
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found"
        )
    
    return location


@router.put("/{location_id}", response_model=LocationResponse)
def update_location(
    location_id: int,
    location_data: LocationUpdate,
    request: Request,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Update location (Admin only)
    """
    location = db.query(Location).filter(Location.id == location_id).first()
    
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found"
        )
    
    # Update fields
    update_data = location_data.model_dump(exclude_unset=True)
    
    # Validate coordinates if being updated
    if 'latitude' in update_data or 'longitude' in update_data:
        lat = update_data.get('latitude', location.latitude)
        lon = update_data.get('longitude', location.longitude)
        
        if not GeolocationService.validate_coordinates(lat, lon):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid coordinates"
            )
    
    for field, value in update_data.items():
        setattr(location, field, value)
    
    db.commit()
    db.refresh(location)
    
    # Create audit log
    create_audit_log(
        db=db,
        user_id=current_user.id,
        action="LOCATION_UPDATED",
        entity_type="location",
        entity_id=location.id,
        details=update_data,
        request=request
    )
    
    return location


@router.delete("/{location_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_location(
    location_id: int,
    request: Request,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Soft delete location by setting is_active to False (Admin only)
    """
    location = db.query(Location).filter(Location.id == location_id).first()
    
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found"
        )
    
    # Soft delete
    location.is_active = False
    db.commit()
    
    # Create audit log
    create_audit_log(
        db=db,
        user_id=current_user.id,
        action="LOCATION_DELETED",
        entity_type="location",
        entity_id=location.id,
        details={"name": location.name},
        request=request
    )
    
    return None
