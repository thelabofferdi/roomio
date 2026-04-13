import uuid
import os
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from fastapi.responses import JSONResponse
from app.core.auth import get_clerk_id

router = APIRouter(prefix="/uploads", tags=["uploads"])

UPLOAD_DIR = "uploads"
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "application/pdf"}
MAX_SIZE = 5 * 1024 * 1024  # 5MB


async def _save_file(file: UploadFile, folder: str) -> str:
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Type de fichier non autorisé")
    contents = await file.read()
    if len(contents) > MAX_SIZE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Fichier trop volumineux (max 5MB)")
    ext = file.filename.rsplit(".", 1)[-1] if "." in file.filename else "jpg"
    filename = f"{uuid.uuid4()}.{ext}"
    path = os.path.join(UPLOAD_DIR, folder, filename)
    with open(path, "wb") as f:
        f.write(contents)
    return f"/uploads/{folder}/{filename}"


@router.post("/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    clerk_id: str = Depends(get_clerk_id),
):
    url = await _save_file(file, "avatars")
    return {"url": url}


@router.post("/housing")
async def upload_housing_photo(
    file: UploadFile = File(...),
    clerk_id: str = Depends(get_clerk_id),
):
    url = await _save_file(file, "housing")
    return {"url": url}


@router.post("/document")
async def upload_document(
    file: UploadFile = File(...),
    clerk_id: str = Depends(get_clerk_id),
):
    url = await _save_file(file, "documents")
    return {"url": url}
