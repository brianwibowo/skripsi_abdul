# Base Image Python Ringan
FROM python:3.9-slim

# Set Working Directory
WORKDIR /app

# Install Dependencies System (jika dibutuhkan oleh Pillow/ONNX)
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy Requirements & Install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy Seluruh Kode ke Container
COPY . .

# Pastikan folder templates ikut tercopy (sudah tercover oleh COPY . .)

# Expose Port 5000
EXPOSE 5000

# Jalankan Aplikasi dengan Gunicorn (Production Ready)
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5000", "app:app"]
