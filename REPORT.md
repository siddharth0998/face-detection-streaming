# Project Report: Real-Time Face Detection Streaming API

**Author:** Siddharth Patel  
**Project Type:** Full-stack real-time computer vision application  
**Primary Constraint:** Face detection without OpenCV

## 1. Executive Summary

This project implements a real-time face detection streaming system. A React frontend captures webcam frames and sends them to a FastAPI backend using WebSockets. The backend performs AI-based face detection, draws a bounding box around the detected face, streams the processed frame back to the browser, and stores bounding-box metadata in PostgreSQL.

The main engineering goal was to build a responsive live video pipeline while avoiding OpenCV completely. The solution uses MediaPipe for face detection, Pillow for image decoding and annotation, NumPy for array conversion, FastAPI for asynchronous networking, and PostgreSQL for historical ROI storage.

## 2. Objectives

- Capture webcam frames in the browser.
- Stream raw JPEG frames to the backend with low latency.
- Detect faces without using OpenCV.
- Draw face bounding boxes on processed frames.
- Stream annotated frames back to the frontend.
- Store Region of Interest (ROI) coordinates in a database.
- Package the full system with Docker Compose.

## 3. Technology Stack

| Area | Tools |
| --- | --- |
| Frontend | React 19, Vite, HTML5 video/canvas APIs |
| Backend | FastAPI, Uvicorn, Python 3.11, asyncio |
| Computer Vision | MediaPipe, Pillow, NumPy |
| Database | PostgreSQL 15, SQLAlchemy async, asyncpg |
| Deployment | Docker, Docker Compose |

## 4. System Architecture

The application is organized into three services: frontend, backend, and database.

```text
React Frontend
  - Captures webcam frames
  - Sends JPEG bytes to backend
  - Displays processed output frames

FastAPI Backend
  - Receives frames through WebSocket ingest
  - Runs face detection and image annotation
  - Stores ROI records asynchronously
  - Streams processed frames through WebSocket output

PostgreSQL Database
  - Stores ROI coordinate history
  - Uses UTC timestamps for consistent time tracking
```

## 5. Frontend Design

The frontend is split into focused components:

- `CameraIngest` starts the webcam, draws video frames to a hidden canvas, converts those frames to JPEG blobs, and sends them through the ingest WebSocket.
- `ProcessedFeed` receives processed frame bytes and renders them through an image element.
- `useWebSocket` centralizes WebSocket setup, connection state, cleanup, and message sending.

Frames are captured at approximately 10 FPS using a 100 ms interval. This keeps the data rate manageable while still providing a live streaming experience.

The output component creates temporary Blob URLs for incoming frames and revokes them after image load. This prevents memory buildup during long-running streams.

## 6. Backend Design

The backend uses FastAPI for HTTP and WebSocket handling.

### 6.1 WebSocket Flow

The backend exposes two WebSocket endpoints:

- `/api/v1/stream/ingest` receives JPEG bytes from the frontend.
- `/api/v1/stream/out` sends processed JPEG bytes back to the frontend.

The ingest endpoint processes each received frame and places the output in an in-memory queue. The output endpoint consumes from that queue and sends processed frames to the browser.

### 6.2 Queue Strategy

The frame queue uses `maxsize=5`. If the queue fills, the oldest frame is dropped before adding the newest processed frame.

This is important for real-time streaming. In a live camera feed, showing a recent frame is more useful than preserving every delayed frame. The design favors freshness and responsiveness over perfect frame retention.

### 6.3 Database Writes

When a face is detected, the backend creates an ROI record containing:

- `x_min`
- `y_min`
- `width`
- `height`

The database write runs as a background task so it does not block the WebSocket loop. The database model also stores a UUID and a timezone-aware UTC timestamp.

## 7. No OpenCV Implementation

A key requirement was to avoid OpenCV. The project replaces the common OpenCV workflow with:

1. Raw JPEG bytes are decoded using Pillow.
2. The Pillow image is converted to a NumPy array.
3. MediaPipe detects the face and returns normalized bounding-box values.
4. Normalized coordinates are converted into pixel coordinates using the image width and height.
5. A 30% padding adjustment is applied to improve full-face coverage.
6. Pillow's `ImageDraw` draws the bounding box.
7. The processed image is encoded back into JPEG bytes.

This approach satisfies the no-OpenCV constraint while still using a reliable face detection model.

## 8. Data Model

The PostgreSQL table is represented by the `RegionOfInterest` SQLAlchemy model.

| Field | Type | Purpose |
| --- | --- | --- |
| `id` | UUID | Unique record identifier |
| `timestamp` | DateTime with timezone | UTC detection time |
| `x_min` | Integer | Left coordinate of bounding box |
| `y_min` | Integer | Top coordinate of bounding box |
| `width` | Integer | Bounding-box width |
| `height` | Integer | Bounding-box height |

The REST endpoint `/api/v1/roi/?limit=50` returns recent records ordered from newest to oldest.

## 9. Deployment Strategy

Docker Compose starts the system as three containers:

- `frontend`: React/Vite application served on port `3000`.
- `backend`: FastAPI application served on port `8000`.
- `db`: PostgreSQL database served on port `5432`.

The backend waits for the database health check before starting. PostgreSQL data is stored in the `pgdata` named volume so records survive container restarts.

## 10. Strengths

- Clean producer/consumer WebSocket separation.
- No OpenCV dependency in the computer vision pipeline.
- Bounded queue prevents unbounded memory growth.
- Frame dropping keeps the stream close to real time.
- Async database access avoids blocking the live stream.
- Docker Compose makes the project easy to run locally.

## 11. Limitations

- The current frontend assumes the backend is available at `localhost:8000`.
- The vision pipeline assumes one primary face per frame.
- Processed frames are shared through an in-memory queue, so the design is intended for a simple local demo rather than multi-instance backend scaling.
- Authentication and production-grade CORS restrictions are not included.

## 12. Future Improvements

- Move WebSocket URLs into environment-based frontend configuration.
- Add support for multiple faces in a single frame.
- Add automated backend tests for ROI conversion and frame-processing behavior.
- Add frontend connection retry/backoff handling.
- Add a small dashboard for browsing historical ROI records.
- Add deployment-specific CORS configuration for production.

## 13. Conclusion

The project successfully demonstrates real-time face detection streaming with a full-stack architecture and a strict no-OpenCV implementation. The design balances responsiveness, simplicity, and clear separation of responsibilities across the frontend, backend, vision pipeline, and database layers.
