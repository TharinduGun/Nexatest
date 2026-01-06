from app.services.storage import job_store
from app.models.job import Job, JobStatus
from app.services.parsing.orchestrator import Orchestrator
import asyncio
import os

orchestrator = Orchestrator()

async def process_document_job(job_id: str):
    """
    Background worker function to process the document.
    """
    job = await job_store.get_job(job_id)
    if not job:
        print(f"Job {job_id} not found")
        return

    try:
        # Update status to PROCESSING
        job.status = JobStatus.PROCESSING
        await job_store.update_job(job)

        # Get file path
        # Assuming we can reconstruct it or stored it. 
        # In ingestion we stored file_path in storage but didn't save it in Job model explicitly?
        # Ah, we saved filename. Let's assume standard upload dir.
        # Ideally we should store full path in Job metadata or reconstruct it.
        # Let's fix ingestion to store "file_path" in metadata or just look in uploads/
        
        # NOTE: For now, reconstructing from ID + Extension in basic ingestion logic
        # But we need the actual path.
        # Let's assume we can find it in "uploads/" + job.file_id + extension
        
        upload_dir = "uploads"
        # We need the extension to find the file.
        file_path = os.path.join(upload_dir, f"{job.file_id}{job.metadata.extension}")
        
        # Run Orchestrator (CPU bound, should run in threadpool ideally, but simple await for now)
        # Using to_thread for blocking IO/CPU work
        result = await asyncio.to_thread(orchestrator.process, job.job_id, file_path, job.metadata.extension)
        
        # Update Job with Result
        job.status = JobStatus.COMPLETED
        job.result = result
        await job_store.update_job(job)
        
    except Exception as e:
        job.status = JobStatus.FAILED
        job.error = str(e)
        await job_store.update_job(job)

