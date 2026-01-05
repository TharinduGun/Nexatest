import json
import os
import aiofiles
from typing import Optional
from app.models.job import Job
from datetime import datetime

JOB_STORE_DIR = "jobs"

class FileSystemJobStore:
    def __init__(self):
        if not os.path.exists(JOB_STORE_DIR):
            os.makedirs(JOB_STORE_DIR)

    def _get_path(self, job_id: str) -> str:
        return os.path.join(JOB_STORE_DIR, f"{job_id}.json")

    async def create_job(self, job: Job) -> Job:
        path = self._get_path(job.job_id)
        # Using model_dump for Pydantic v2 compat, or dict() for v1
        data = job.model_dump(mode='json')
        async with aiofiles.open(path, mode='w') as f:
            await f.write(json.dumps(data, indent=2))
        return job

    async def get_job(self, job_id: str) -> Optional[Job]:
        path = self._get_path(job_id)
        if not os.path.exists(path):
            return None
        
        async with aiofiles.open(path, mode='r') as f:
            content = await f.read()
            data = json.loads(content)
            return Job(**data)

    async def update_job(self, job: Job) -> Job:
        job.updated_at = datetime.now()
        await self.create_job(job) # Storage is same as create (overwrite)
        return job

# Singleton instance
job_store = FileSystemJobStore()
