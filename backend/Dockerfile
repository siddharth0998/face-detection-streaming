FROM python:3.11-slim

WORKDIR /app

# Install system dependencies needed for Pillow and MediaPipe
# Changed libgl1-mesa-glx to libgl1 for newer Debian/ARM compatibility
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run with Uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]