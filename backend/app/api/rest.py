from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..services.database import get_db
from ..models.roi import RegionOfInterest

router = APIRouter(prefix="/api/v1/roi", tags=["ROI Data"])

@router.get("/")
async def get_historical_roi(limit: int = 50, db: AsyncSession = Depends(get_db)):
    """Fetch the most recent region of interest detections"""
    # Query Postgres: SELECT * FROM regions_of_interest ORDER BY timestamp DESC LIMIT 50
    query = select(RegionOfInterest).order_by(RegionOfInterest.timestamp.desc()).limit(limit)
    result = await db.execute(query)
    
    # Extract the actual objects from the SQLAlchemy result
    rois = result.scalars().all()
    return rois