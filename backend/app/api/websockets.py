import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

# Import our custom logic
from ..services.vision import process_frame
from ..services.database import AsyncSessionLocal
from ..models.roi import RegionOfInterest

router = APIRouter(prefix="/api/v1/stream", tags=["Streaming"])

# In-memory queue to pass frames between the producer (ingest) and consumer (out).
# maxsize=5 prevents memory leaks if the frontend tab lags and can't consume fast enough.
frame_queue = asyncio.Queue(maxsize=5) 

async def save_roi_to_db(roi_data: dict):
    """
    Background task to save bounding box data.
    We use AsyncSessionLocal directly because this runs outside the normal HTTP request lifecycle.
    """
    if not roi_data:
        return
    
    async with AsyncSessionLocal() as session:
        new_roi = RegionOfInterest(**roi_data)
        session.add(new_roi)
        await session.commit()

@router.websocket("/ingest")
async def websocket_ingest(websocket: WebSocket):
    await websocket.accept()
    print("🎥 Ingest client connected")
    try:
        while True:
            # 1. Receive raw JPEG bytes from frontend camera
            frame_bytes = await websocket.receive_bytes()
            
            # 2. Process frame (Detect Face & Draw Box - NO OpenCV!)
            # This is where our Chapter 3 magic happens
            processed_bytes, roi = process_frame(frame_bytes)
            
            # 3. Fire-and-forget DB save (non-blocking)
            if roi:
                asyncio.create_task(save_roi_to_db(roi))
            
            # 4. Push to output queue
            if frame_queue.full():
                # If queue is full, drop the oldest frame to maintain real-time speed
                await frame_queue.get() 
            await frame_queue.put(processed_bytes)
            
    except WebSocketDisconnect:
        print("❌ Ingest client disconnected.")

@router.websocket("/out")
async def websocket_output(websocket: WebSocket):
    await websocket.accept()
    print("📺 Output client connected")
    try:
        while True:
            # Consume processed frames and broadcast to the viewer
            processed_bytes = await frame_queue.get()
            await websocket.send_bytes(processed_bytes)
    except WebSocketDisconnect:
        print("❌ Output client disconnected.")