from fastapi import APIRouter

from app.api.routes import analyze, ml, nlp, system

api_router = APIRouter()
api_router.include_router(system.router, tags=["system"])
api_router.include_router(nlp.router, tags=["nlp"])
api_router.include_router(ml.router, tags=["ml"])
api_router.include_router(analyze.router, tags=["analyze"])
