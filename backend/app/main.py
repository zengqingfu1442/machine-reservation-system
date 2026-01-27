from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1 import api_router
from app.db import engine, Base
from app.db.session import AsyncSessionLocal
from sqlalchemy import select
from app.models import User, UserRole
from app.core.security import get_password_hash


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create admin user on first startup if env vars provided
    admin_username = settings.ADMIN_USERNAME
    admin_email = settings.ADMIN_EMAIL
    admin_password = settings.ADMIN_PASSWORD
    if admin_username and admin_password:
        async with AsyncSessionLocal() as session:
            # Check existing by username or email
            stmt = select(User).where((User.username == admin_username) | (User.email == admin_email))
            result = await session.execute(stmt)
            existing = result.scalar_one_or_none()
            if not existing:
                user = User(
                    username=admin_username,
                    email=admin_email or f"{admin_username}@local",
                    password_hash=get_password_hash(admin_password),
                    role=UserRole.ADMIN,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
    yield
    # Shutdown: Close engine
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    description="Machine Reservation & SSH Access Management System",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url=f"{settings.API_V1_PREFIX}/docs",
    redoc_url=f"{settings.API_V1_PREFIX}/redoc",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": settings.APP_NAME}


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "docs": f"{settings.API_V1_PREFIX}/docs",
        "health": "/health",
    }
