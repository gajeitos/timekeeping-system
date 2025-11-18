from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class TimeEntry(Base):
    __tablename__ = "time_entries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    location_id = Column(Integer, ForeignKey("locations.id", ondelete="CASCADE"), nullable=False)
    
    clock_in_time = Column(DateTime(timezone=True), nullable=False, index=True)
    clock_in_latitude = Column(Numeric(10, 8), nullable=False)
    clock_in_longitude = Column(Numeric(11, 8), nullable=False)
    
    clock_out_time = Column(DateTime(timezone=True), nullable=True, index=True)
    clock_out_latitude = Column(Numeric(10, 8), nullable=True)
    clock_out_longitude = Column(Numeric(11, 8), nullable=True)
    
    total_hours = Column(Numeric(5, 2), nullable=True)
    notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="time_entries")
    location = relationship("Location", back_populates="time_entries")
    
    def __repr__(self):
        return f"<TimeEntry(id={self.id}, user_id={self.user_id}, location_id={self.location_id})>"
