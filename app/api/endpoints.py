from fastapi import APIRouter
from app.api import upload_route

router = APIRouter()

router.include_router(upload_route.router, tags=["Upload"])
