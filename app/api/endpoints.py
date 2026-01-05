from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException
from app.services import ingestion, storage, background
from app.models.job import Job, FileMetadata

router = APIRouter()

@router.post("/upload")
async def upload_file(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    # 1. Save File
    file_info = ingestion.save_upload(file)
    
    # 2. Create Job
    job = Job(
        file_id=file_info["file_id"],
        metadata=FileMetadata(
            filename=file_info["filename"],
            file_size_bytes=0, # We should get this from ingestion ideally
            content_type=file_info["file_type"], 
            extension=file_info["extension"]
        )
    )
    await storage.job_store.create_job(job)

    # 3. Trigger Background Task
    background_tasks.add_task(background.process_document_job, job.job_id)

    return {"job_id": job.job_id, "status": "QUEUED"}

@router.get("/jobs/{job_id}")
async def get_job_status(job_id: str):
    job = await storage.job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
