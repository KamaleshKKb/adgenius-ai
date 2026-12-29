
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import hashlib

app = FastAPI(
    title="AdGenius AI API",
    description="Backend API for AdGenius AI Product Marketing Studio",
    version="0.2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://kamaleshkkb.github.io"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 5 * 1024 * 1024

@app.get("/")
def home():
    return {
        "message": "Welcome to AdGenius AI API",
        "status": "running"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "AdGenius AI Backend"
    }

def detect_image_type(data):
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"

    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"

    if (
        len(data) >= 12
        and data[:4] == b"RIFF"
        and data[8:12] == b"WEBP"
    ):
        return "image/webp"

    return None

@app.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):
    allowed_extensions = {
        ".jpg", ".jpeg", ".png", ".webp"
    }

    filename = file.filename or ""
    extension = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are allowed."
        )

    total_size = 0
    image_start = bytearray()
    sha256 = hashlib.sha256()

    try:
        while True:
            chunk = await file.read(1024 * 1024)

            if not chunk:
                break

            total_size += len(chunk)

            if total_size > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="Image size must not exceed 5 MB."
                )

            if len(image_start) < 12:
                image_start.extend(
                    chunk[:12 - len(image_start)]
                )

            sha256.update(chunk)

    finally:
        await file.close()

    detected_type = detect_image_type(bytes(image_start))

    if not detected_type:
        raise HTTPException(
            status_code=400,
            detail="Invalid or unsupported image file."
        )

    extension_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp"
    }

    if extension_types[extension] != detected_type:
        raise HTTPException(
            status_code=400,
            detail="Image extension does not match its content."
        )

    return {
        "status": "validated",
        "message": "Image received and validated. Permanent storage is not configured yet.",
        "filename": filename,
        "content_type": detected_type,
        "size_bytes": total_size,
        "sha256": sha256.hexdigest()
    }
