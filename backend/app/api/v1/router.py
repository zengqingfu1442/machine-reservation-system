from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, public_keys, machines, assignments

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(public_keys.router)
api_router.include_router(machines.router)
api_router.include_router(assignments.router)
