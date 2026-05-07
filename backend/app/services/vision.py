import io
import numpy as np
from PIL import Image, ImageDraw
import mediapipe as mp

# Initialize MediaPipe Face Detection
# We do this globally so the model loads once into memory, not on every frame
mp_face_detection = mp.solutions.face_detection
face_detector = mp_face_detection.FaceDetection(
    model_selection=0, # 0 is best for faces within 2 meters (webcam distance)
    min_detection_confidence=0.5
)

def process_frame(frame_bytes: bytes) -> tuple[bytes, dict | None]:
    """
    Decodes bytes, detects face, and draws a minimal bounding box 
    using ONLY Pillow and MediaPipe (No OpenCV).
    
    Returns:
        tuple: (processed_jpeg_bytes, roi_dictionary)
    """
    try:
        # 1. Decode bytes into a Pillow Image (No OpenCV!)
        # We use convert("RGB") because MediaPipe expects standard RGB format
        img = Image.open(io.BytesIO(frame_bytes)).convert("RGB")
        
        # 2. Convert Pillow image to a NumPy array for MediaPipe inference
        img_np = np.array(img)
        
        # 3. Run Inference
        results = face_detector.process(img_np)
        
        roi_data = None
        
        if results.detections:
            # The prompt says "Assume only one face will be present"
            detection = results.detections[0]
            bboxC = detection.location_data.relative_bounding_box
            
            # MediaPipe returns normalized coordinates (0.0 to 1.0). 
            # We must multiply by image dimensions to get actual pixels.
            iw, ih = img.size
            x = int(bboxC.xmin * iw)
            y = int(bboxC.ymin * ih)
            w = int(bboxC.width * iw)
            h = int(bboxC.height * ih)

            padding = 0.30
            x_pad = w * padding
            y_pad = h * padding

            x = int(x - (x_pad / 2))
            y = int(y - (y_pad / 2))
            w = int(w + x_pad)
            h = int(h + y_pad)

            x = max(0, x)
            y = max(0, y)
            
            # Format data for our Postgres database schema
            roi_data = {"x_min": x, "y_min": y, "width": w, "height": h}
            
            # 4. Draw the bounding box using Pillow (No OpenCV!)
            draw = ImageDraw.Draw(img)
            # Pillow rectangle expects [x0, y0, x1, y1] (top-left and bottom-right corners)
            draw.rectangle([x, y, x + w, y + h], outline="red", width=4)
            
        # 5. Encode the modified Pillow image back to JPEG bytes
        out_buffer = io.BytesIO()
        img.save(out_buffer, format="JPEG")
        
        return out_buffer.getvalue(), roi_data
        
    except Exception as e:
        print(f"Error processing frame: {e}")
        # Pragmatism: If processing fails (e.g., corrupted bytes), 
        # return the original frame so the stream doesn't crash.
        return frame_bytes, None