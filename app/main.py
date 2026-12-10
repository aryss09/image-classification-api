
from fastapi import FastAPI, UploadFile, File, HTTPException
from PIL import Image, UnidentifiedImageError
from io import BytesIO

from app.model import ImageClassifier
from app.schemas import (
    ClassificationResponse
)

# Inisialisasi aplikasi FastAPI
app = FastAPI(
    title="Image Classification API",
    description=(
        "REST API untuk klasifikasi gambar "
        "menggunakan pretrained MobileNetV2."
    ),
    version="1.0.0"
)

# Memuat model saat aplikasi dijalankan
classifier = ImageClassifier()

@app.get("/")
def home():

    return {
        "message": "Image Classification API is running",
        "model": "MobileNetV2",
        "framework": "PyTorch",
        "status": "ready"
    }

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model": "MobileNetV2"
    }

@app.post(
    "/predict",
    response_model=ClassificationResponse
)
async def predict_image(
    file: UploadFile = File(...)
):

    # Memeriksa tipe file
    if file.content_type not in [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Format gambar harus JPEG, PNG, atau WEBP"
        )

    try:

        # Membaca file gambar
        contents = await file.read()

        # Membatasi ukuran file maksimal 10 MB
        if len(contents) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="Ukuran gambar maksimal 10 MB"
            )

        # Membuka gambar
        image = Image.open(
            BytesIO(contents)
        ).convert("RGB")

        # Melakukan klasifikasi
        predictions = classifier.predict(image)

        # Mengembalikan hasil
        return ClassificationResponse(
            filename=file.filename or "unknown",
            model="MobileNetV2",
            predictions=predictions
        )

    except HTTPException:
        raise

    except (
        UnidentifiedImageError,
        OSError,
        ValueError
    ):
        raise HTTPException(
            status_code=400,
            detail="File gambar tidak valid"
        )

    finally:
        await file.close()
