from fastapi import APIRouter, UploadFile, File
from app.services import ingestion

router = APIRouter()

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    result = ingestion.save_upload(file)
    return result

