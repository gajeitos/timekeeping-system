from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.models.user import User
from app.models.location import Location
from app.models.qr_code import QRCode
from app.api.deps import get_current_admin_user, create_audit_log
from app.services.qr_service import QRService

router = APIRouter(prefix="/locations", tags=["QR Code Management"])


@router.get("/{location_id}/qr-code")
def get_qr_code(
    location_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Get current active QR code for a location (Admin only)
    Generates new one if none exists or if expired
    """
    # Check if location exists
    location = db.query(Location).filter(Location.id == location_id).first()
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found"
        )
    
    if not location.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Location is inactive"
        )
    
    # Check for existing active QR code
    existing_qr = db.query(QRCode).filter(
        QRCode.location_id == location_id,
        QRCode.is_active == True,
        QRCode.expires_at > datetime.utcnow()
    ).first()
    
    if existing_qr:
        # Return existing QR code (we need to regenerate the encrypted data)
        qr_data = QRService.generate_qr_code_data(location_id)
        
        return {
            "qr_code_data": qr_data["encrypted_data"],
            "expires_at": existing_qr.expires_at.isoformat(),
            "qr_image_base64": QRService.generate_qr_image(qr_data["encrypted_data"])
        }
    
    # Generate new QR code
    qr_data = QRService.generate_qr_code_data(location_id)
    
    # Deactivate old QR codes for this location
    db.query(QRCode).filter(QRCode.location_id == location_id).update({"is_active": False})
    
    # Save new QR code
    new_qr = QRCode(
        location_id=location_id,
        code_hash=qr_data["code_hash"],
        expires_at=qr_data["expires_at"],
        is_active=True
    )
    
    db.add(new_qr)
    db.commit()
    
    return {
        "qr_code_data": qr_data["encrypted_data"],
        "expires_at": qr_data["expires_at"].isoformat(),
        "qr_image_base64": QRService.generate_qr_image(qr_data["encrypted_data"])
    }


@router.post("/{location_id}/qr-code/regenerate")
def regenerate_qr_code(
    location_id: int,
    request: Request,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """
    Manually regenerate QR code for a location (Admin only)
    """
    # Check if location exists
    location = db.query(Location).filter(Location.id == location_id).first()
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found"
        )
    
    if not location.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Location is inactive"
        )
    
    # Generate new QR code
    qr_data = QRService.generate_qr_code_data(location_id)
    
    # Deactivate all old QR codes for this location
    db.query(QRCode).filter(QRCode.location_id == location_id).update({"is_active": False})
    
    # Save new QR code
    new_qr = QRCode(
        location_id=location_id,
        code_hash=qr_data["code_hash"],
        expires_at=qr_data["expires_at"],
        is_active=True
    )
    
    db.add(new_qr)
    db.commit()
    
    # Create audit log
    create_audit_log(
        db=db,
        user_id=current_user.id,
        action="QR_CODE_REGENERATED",
        entity_type="qr_code",
        entity_id=new_qr.id,
        details={"location_id": location_id, "location_name": location.name},
        request=request
    )
    
    return {
        "qr_code_data": qr_data["encrypted_data"],
        "expires_at": qr_data["expires_at"].isoformat(),
        "qr_image_base64": QRService.generate_qr_image(qr_data["encrypted_data"])
    }
