import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, DateTime
from sqlalchemy.dialects.postgresql import UUID
from ..services.database import Base

class RegionOfInterest(Base):
    __tablename__ = "regions_of_interest"

    # UUIDs are generally better for distributed systems and API security than auto-incrementing integers
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Store timestamps with timezone info, indexed for fast querying later
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True)
    
    # Bounding box coordinates
    x_min = Column(Integer, nullable=False)
    y_min = Column(Integer, nullable=False)
    width = Column(Integer, nullable=False)
    height = Column(Integer, nullable=False)