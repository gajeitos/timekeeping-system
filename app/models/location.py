from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.time_entry import TimeEntry
from app.models.qr_code import QRCode



class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    address = Column(Text)
    latitude = Column(Numeric(10, 8), nullable=False)
    longitude = Column(Numeric(11, 8), nullable=False)
    radius_meters = Column(Integer, default=50)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    qr_codes = relationship("QRCode", back_populates="location", cascade="all, delete-orphan")
    time_entries = relationship("TimeEntry", back_populates="location")

    def __repr__(self):
        return f"<Location(id={self.id}, name={self.name})>"
